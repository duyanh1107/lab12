# Lab 12 - Complete Production Agent

This folder combines the main Day 12 concepts into one production-style project.

## Deliverable Checklist

- [x] Dockerfile (multi-stage)
- [x] docker-compose.yml
- [x] .dockerignore
- [x] Health endpoint (`GET /health`)
- [x] Readiness endpoint (`GET /ready`)
- [x] API key authentication
- [x] Rate limiting
- [x] Cost guard
- [x] Config from environment variables
- [x] Structured logging
- [x] Graceful shutdown
- [x] Railway or Render deployment config

## Structure

```text
06-lab-complete/
├── app/
│   ├── main.py
│   ├── config.py
│   ├── auth.py
│   ├── rate_limiter.py
│   └── cost_guard.py
├── utils/
│   └── mock_llm.py
├── Dockerfile
├── docker-compose.yml
├── railway.toml
├── render.yaml
├── .env.example
├── .dockerignore
└── requirements.txt
```

## Local Run

```bash
cp .env.example .env.local
docker compose up
curl http://localhost:8000/health
```

## Deployment Note

The repo structure and config files are ready for deployment. Actual Docker build, container verification, and cloud deployment were not executed from the current machine because it is a company-managed laptop that does not allow Docker Desktop installation or runtime use.
