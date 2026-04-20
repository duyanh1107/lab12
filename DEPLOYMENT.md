# Deployment Information

## Public URL
No real public URL is available yet.

Reason: this work is being completed on a company-managed laptop that does not allow Docker Desktop installation or runtime access. Because of that, the Docker build, container verification, and final cloud deployment steps could not be completed directly from this machine.

## Platform
Planned platform: Railway or Render

Current status: deployment configuration is ready in the repo, but the service has not been deployed from this environment.

## Test Commands

### Health Check
```bash
curl https://your-agent.railway.app/health
# Expected: {"status":"ok"}
```

### API Test
```bash
curl -X POST https://your-agent.railway.app/ask \
  -H "X-API-Key: YOUR_KEY" \
  -H "Content-Type: application/json" \
  -d "{\"question\":\"Hello\"}"
```

## Environment Variables Set
- `PORT`
- `OPENAI_API_KEY`
- `AGENT_API_KEY`
- `JWT_SECRET`
- `RATE_LIMIT_PER_MINUTE`
- `DAILY_BUDGET_USD`
- `REDIS_URL`
- `ALLOWED_ORIGINS`

## Deployment Notes
- `06-lab-complete/railway.toml` is ready for Railway deployment.
- `06-lab-complete/render.yaml` is ready for Render deployment.
- `06-lab-complete/Dockerfile` already uses a multi-stage build, non-root runtime user, and health check.
- `06-lab-complete/docker-compose.yml` already defines the application stack for local production-like testing.
- A verified public URL and production screenshots are still unavailable because Docker cannot be used on this company laptop.

## Screenshots
- `screenshots/dashboard.png`: not available yet
- `screenshots/running.png`: not available yet
- `screenshots/test.png`: not available yet

Reason: Docker-based local verification and the final deployment flow could not be completed on this company laptop.
