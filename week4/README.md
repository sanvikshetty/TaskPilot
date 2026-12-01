# Week 4 — TaskPilot SaaS: DevOps, Deployment & Monitoring

Week 4 takes the Week 3 TaskPilot Blog API and adds the operational pieces needed to run it as a small SaaS-style service: containerisation, a PostgreSQL-backed local stack, CI checks, health endpoints, structured request logs, basic metrics and live WebSocket updates.

## Architecture

```text
Browser UI (/app) + Swagger UI (/docs)
        |
        v
  FastAPI application  <---- WebSocket /ws/updates
        |
        v
    PostgreSQL
        |
        +---- /health/live
        +---- /health/ready
        +---- /metrics
                 |
                 v
             Prometheus
                 |
                 v
               Grafana
```

The API keeps the Week 3 features: JWT authentication, post CRUD, comments, likes, search and pagination. Week 4 adds:

- Lightweight browser frontend at `/app` for account creation, sign-in, publishing, listing and liking posts
- Docker image built from the repository root
- Docker Compose services for the API and PostgreSQL
- GitHub Actions workflow to compile, test and build the image
- Liveness and database-readiness endpoints
- Request/error counters at `/metrics` for Prometheus scraping
- Request logs with method, path, status and response duration
- WebSocket endpoint `/ws/updates` that broadcasts new-post events
- Render Docker deployment blueprint
- Swagger / OpenAPI documentation at `/docs`

## Run with Docker Compose

Requirements: Docker Desktop (or Docker Engine) with the Compose plugin.

From the repository root, copy the environment template:

**Windows PowerShell**
```powershell
Copy-Item week4/.env.example week4/.env
```

**macOS / Linux**
```bash
cp week4/.env.example week4/.env
```

Edit `week4/.env`. Set unique values for `POSTGRES_PASSWORD` and `JWT_SECRET`. Use a long random JWT secret; do not commit the real `.env` file.

Start the stack:

```bash
docker compose --env-file week4/.env -f week4/docker-compose.yml up --build
```

Open:
- API: http://localhost:8000
- Swagger UI: http://localhost:8000/docs
- Liveness: http://localhost:8000/health/live
- Readiness: http://localhost:8000/health/ready
- Prometheus metrics: http://localhost:8000/metrics
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3000 (login: `admin` and the `GRAFANA_PASSWORD` from your `.env`)
- TaskPilot web app: http://localhost:8000/app

Stop the stack with:

```bash
docker compose --env-file week4/.env -f week4/docker-compose.yml down
```

Add `-v` to the down command only when you intentionally want to delete the local PostgreSQL volume and its data.

## CI/CD with GitHub Actions

The workflow is `.github/workflows/week4-ci.yml`. It runs when relevant Week 3 / Week 4 files change on `main`, and on pull requests targeting `main`.

1. Checks out the repository.
2. Sets up Python 3.12 and installs the API dependencies.
3. Compiles the Python application.
4. Runs the Week 3 API test suite.
5. Builds the Week 4 Docker image after tests pass.

This workflow provides continuous integration and a repeatable container build. It does not automatically publish or deploy an image.

## Cloud deployment (Render)

A Docker-based Render blueprint is provided at `week4/render.yaml`.

1. Push the repository to GitHub.
2. In Render, create a new Blueprint and select this repository.
3. Configure `DATABASE_URL` to point to a managed PostgreSQL database. Use the provider's PostgreSQL connection string.
4. Let Render generate `JWT_SECRET`, or set a strong secret yourself.
5. Deploy and check the service's `/health/ready` endpoint.

The blueprint intentionally leaves `DATABASE_URL` for the deployer to supply. Do not use the local Compose password or a committed secret for a public deployment. A managed PostgreSQL database is recommended because local container filesystems may be ephemeral.

## Monitoring and troubleshooting

- **Liveness** (`GET /health/live`): confirms the API process responds.
- **Readiness** (`GET /health/ready`): runs a lightweight database query and returns HTTP 503 if the database is unavailable.
- **Metrics** (`GET /metrics`): exposes request and 5xx counters in Prometheus text format.
- **Logs**: each completed HTTP request logs its method, path, status code and duration. Set `LOG_LEVEL` to `DEBUG`, `INFO`, `WARNING` or `ERROR` as needed.
- **Live updates**: connect to `ws://localhost:8000/ws/updates`; a new-post event is broadcast when a post is created.

The in-memory WebSocket connection manager and request counters are intended for a single-instance learning deployment. A horizontally scaled production service should use a shared broker (such as Redis or a managed pub/sub service) for cross-instance events, and a shared metrics/observability setup.

## API documentation

FastAPI generates OpenAPI documentation automatically:
- Swagger UI: `/docs`
- ReDoc: `/redoc`
- OpenAPI JSON: `/openapi.json`

## Project structure

```text
week3/
  app/                 FastAPI application, models, auth and API routes
  tests/               API tests
  docs/                URL shortener and database design notes
week4/
  Dockerfile            Container image definition
  docker-compose.yml    API + PostgreSQL + monitoring stack
  prometheus.yml        Prometheus scrape configuration
  grafana/              Provisioned Prometheus datasource and API overview dashboard
  web/                  Lightweight browser frontend
  render.yaml           Render deployment blueprint
  .env.example          Local environment variable template
  README.md             Week 4 setup and operations guide
.github/workflows/
  week4-ci.yml          Automated compile, test and Docker build
```

## Before calling this production-ready

The web client is intentionally lightweight and served by FastAPI; it is not a separate React/Next.js build. This is a learning project with production-oriented foundations, not a fully hardened commercial SaaS. Before real users or sensitive data are introduced, add database migrations, stronger automated security tests, shared Redis-backed rate limiting and WebSocket messaging, managed secrets, backups, TLS/custom domain configuration, alerting, and a formal deployment approval/release process.

## Verification status

The configuration and application changes are committed to the repository. Run the Docker Compose instructions and the CI workflow to verify them in your own environment before describing the app as deployed or production-verified.
