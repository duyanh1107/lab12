# Day 12 Lab - Mission Answers

## Part 1: Localhost vs Production

### Exercise 1.1: Anti-patterns found
1. `OPENAI_API_KEY` is hardcoded directly in code in `develop/app.py`.
2. `DATABASE_URL` is also hardcoded, including username and password.
3. Config values like `DEBUG` and `MAX_TOKENS` are fixed in code instead of coming from environment variables.
4. The app uses `print()` for logging instead of structured logging.
5. It logs the API key to stdout, which leaks secrets into logs.
6. There is no `/health` endpoint for liveness checks.
7. The server binds to `localhost`, so it will not accept external traffic in containers/cloud.
8. The port is hardcoded to `8000` instead of reading `PORT`.
9. `reload=True` is enabled in the startup command, which is a development-only setting.
10. There is no graceful shutdown handling for deployment platforms that send `SIGTERM`.

### Exercise 1.3: Comparison table
| Feature | Basic | Advanced | Why Important? |
|---------|-------|----------|----------------|
| Config | Hardcoded in source | Loaded from environment via `config.py` | Makes dev, staging, and production configurable without editing code |
| Secrets | API key and DB URL are stored in code | Secrets are read from env vars such as `OPENAI_API_KEY` and `AGENT_API_KEY` | Prevents secret leaks in Git and logs |
| Host/Port | `localhost:8000` is fixed | `HOST` and `PORT` are configurable, default host is `0.0.0.0` | Required for containers and cloud platforms |
| Health check | No `/health` endpoint | `/health` returns status, uptime, version, environment, and timestamp | Lets platforms detect failed containers and restart them |
| Readiness | No readiness signal | `/ready` returns `503` until startup completes | Prevents traffic being sent to an app that is not ready yet |
| Logging | `print()` statements | Structured JSON logging with `logging` | Easier to search, aggregate, and monitor in production |
| Shutdown | Abrupt stop | Lifespan shutdown plus `SIGTERM` hook | Lets in-flight requests finish cleanly |
| CORS | Not configured | Controlled via `ALLOWED_ORIGINS` env var | Safer and more flexible for browser clients |
| Validation | Minimal request validation | Rejects empty `question` with HTTP `422` | Prevents bad input from reaching business logic |
| Runtime metadata | Almost none | Returns app name, version, environment, and metrics | Helps debugging and observability |

## Part 2: Docker

### Exercise 2.1: Dockerfile questions
1. Base image: `python:3.11`.
2. Working directory: `/app`.
3. `COPY requirements.txt` happens before copying the rest of the source so Docker can reuse the dependency-install layer when app code changes but dependencies do not.
4. `CMD` sets the default command that can be overridden at runtime, while `ENTRYPOINT` makes the container behave like a fixed executable. This Dockerfile uses `CMD ["python", "app.py"]`.

### Exercise 2.3: Multi-stage build
- Stage 1 (`builder`) installs build dependencies like `gcc` and `libpq-dev`, then installs Python packages into `/root/.local`.
- Stage 2 (`runtime`) starts from a fresh slim image, creates a non-root user, copies only the installed packages and app code, then runs Uvicorn.
- The final image is smaller because it does not keep the build tools, apt cache, or the full builder filesystem.

### Exercise 2.4: Docker Compose architecture
- Services started: `agent`, `redis`, `qdrant`, and `nginx`.
- `nginx` is the public entry point and proxies traffic to `agent`.
- `agent` depends on `redis` and `qdrant` being healthy before startup.
- `redis` is used for cache/session/rate limiting.
- `qdrant` is the vector database for RAG-style retrieval.
- All services communicate over the internal Docker bridge network named `internal`.
- Only `nginx` exposes ports to the host (`80` and `443`).

### Image size comparison
- Develop image: not measured on this machine.
- Production image: not measured on this machine.
- Reason: this is a company-managed laptop that does not allow Docker Desktop installation or runtime access, so the images could not be built locally to capture exact sizes. Based on the Dockerfiles, the develop image should be larger because it uses `python:3.11`, while the production image should be smaller because it uses `python:3.11-slim` and a multi-stage build.

## Part 3: Cloud Deployment

### Exercise 3.1: Railway deployment
- `railway.toml` uses `NIXPACKS` as the builder.
- The start command is `uvicorn app:app --host 0.0.0.0 --port $PORT`.
- Railway health checks call `/health` with a timeout of `30` seconds.
- Restart policy is `ON_FAILURE` with up to `3` retries.
- A real public URL was not created here because deployment was not run from this environment. The current machine is a company-managed laptop that does not allow Docker Desktop installation or runtime use, so the container build and final deployment verification steps could not be completed directly here.

### Exercise 3.2: Render vs Railway config
- `railway.toml` is focused on one service's build/deploy behavior.
- `render.yaml` defines infrastructure as code for multiple services, including both the web app and a Redis instance.
- Render config explicitly declares region, plan, build/start commands, health check path, env vars, and optional disk settings.
- Render supports `generateValue: true` and `sync: false` for secrets handling in the Blueprint spec.
- Railway is simpler for quick CLI-driven deployment; Render's YAML is broader and more declarative for the whole stack.

### Exercise 3.3: Cloud Run pipeline summary
- `cloudbuild.yaml` defines a CI/CD pipeline with four stages: test, build Docker image, push image, then deploy to Cloud Run.
- The deploy step sets `min-instances=1` to reduce cold starts and `max-instances=10` to limit scaling.
- `service.yaml` adds infrastructure settings such as concurrency (`80`), CPU/memory limits, env vars, Secret Manager references, and health probes for `/health` and `/ready`.
- Cloud Run is the most production-oriented option in this repo because it combines CI/CD, autoscaling, resource settings, and secret management.

## Part 4: API Security

### Exercise 4.1: API key authentication
- The API key is checked in `verify_api_key()` inside `04-api-gateway/develop/app.py`.
- If the header is missing, the app returns HTTP `401` with a message telling the client to include `X-API-Key`.
- If the key is present but wrong, the app returns HTTP `403`.
- Key rotation is done by changing the `AGENT_API_KEY` environment variable and restarting/redeploying the app.

### Exercise 4.2: JWT authentication
- `auth.py` creates JWTs containing `sub` (username), `role`, `iat`, and `exp`.
- `authenticate_user()` checks demo credentials from `DEMO_USERS`.
- `create_token()` signs the JWT with `HS256`.
- `verify_token()` reads `Authorization: Bearer <token>`, validates the token, and returns the user identity plus role.
- The `/auth/token` endpoint is public, while `/ask`, `/me/usage`, and `/admin/stats` depend on JWT verification.

### Exercise 4.3: Rate limiting
- Algorithm used: sliding window counter implemented with a `deque` of timestamps.
- User limit: `10` requests per `60` seconds.
- Admin limit: `100` requests per `60` seconds.
- Admin bypass is not a full bypass, but admins get a much higher limit by switching from `rate_limiter_user` to `rate_limiter_admin`.
- When the limit is exceeded, the app raises HTTP `429` and includes headers like `Retry-After`, `X-RateLimit-Limit`, and `X-RateLimit-Remaining`.

### Exercise 4.4: Cost guard implementation
- The provided `cost_guard.py` already implements the logic in-memory for the demo.
- It tracks per-user input tokens, output tokens, request count, and total cost for the current day.
- It blocks a user with HTTP `402` if the per-user daily budget is exhausted.
- It blocks the whole service with HTTP `503` if the global daily budget is exhausted.
- It logs a warning when a user reaches `80%` of budget.
- In real production, this should be stored in Redis or a database instead of process memory so usage survives restarts and works across multiple instances.

## Part 5: Scaling & Reliability

### Exercise 5.1: Health checks
- `05-scaling-reliability/develop/app.py` already includes both endpoints.
- `/health` is a liveness probe and returns status, uptime, version, environment, timestamp, and a basic memory check.
- `/ready` is a readiness probe and returns HTTP `503` until startup finishes, then returns readiness plus the count of in-flight requests.

### Exercise 5.2: Graceful shutdown
- Graceful shutdown is implemented through FastAPI lifespan logic and a `SIGTERM` handler.
- On shutdown, `_is_ready` is set to `False` so new requests stop being accepted.
- The app waits up to `30` seconds for `_in_flight_requests` to drop to zero.
- Uvicorn is started with `timeout_graceful_shutdown=30`.
- The signal handler mainly logs the event because Uvicorn performs the actual graceful shutdown flow.

### Exercise 5.3: Stateless design
- The production version stores session state outside app memory.
- `save_session()` and `load_session()` use Redis keys like `session:<session_id>`.
- Conversation history is appended through `append_to_history()` and stored centrally with a TTL.
- Because state lives in Redis, any app instance can continue serving the same conversation.
- There is an in-memory fallback only for local demo use, and the file clearly notes that it is not scalable.

### Exercise 5.4: Load balancing
- The production setup expects multiple `agent` instances behind `nginx`.
- `nginx` serves as the reverse proxy/load balancer, while Redis provides shared session storage.
- Because sessions are not stored in instance memory, requests can hit different app replicas without losing conversation continuity.
- The `served_by` field in `/chat` responses helps prove that different instances can serve the same session.

### Exercise 5.5: Stateless test
- `test_stateless.py` creates a session, sends multiple questions, records which instances handled them, then fetches the stored history.
- Success criteria are that the same `session_id` works across multiple requests, more than one instance may appear in `served_by` when the service is scaled, and `/chat/{session_id}/history` still returns the full conversation.
- I did not execute this test here, so the notes above are based on the script logic and service code.
