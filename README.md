# TaskPilot

A hands-on software engineering portfolio built across four internship weeks. Each week's work is kept in its own folder so the progression is easy to follow.

## What's inside

| Week | Focus | Work included |
|---|---|---|
| Week 1 | Python fundamentals | Command-line task manager |
| Week 2 | Data structures and design patterns | Library management system |
| Week 3 | Backend engineering and system design | Blog REST API, JWT authentication, SQL schema design and URL shortener architecture |
| Week 4 | DevOps and deployment | Full-stack TaskPilot web app, Docker, PostgreSQL, GitHub Actions, WebSockets, Prometheus and Grafana |

## Week 4 — Run the full-stack app

The final project extends the Week 3 API with a browser interface, a PostgreSQL-backed Docker setup, live post notifications and a basic monitoring dashboard.

### Start locally with Docker

1. Install Docker Desktop or Docker Engine with Docker Compose.
2. Copy `week4/.env.example` to `week4/.env`.
3. Change the database, JWT and Grafana passwords in that file.
4. From the repository root, run:

```bash
docker compose --env-file week4/.env -f week4/docker-compose.yml up --build
```

Then open:

- Web application: http://localhost:8000/app
- API and Swagger documentation: http://localhost:8000/docs
- Health check: http://localhost:8000/health/ready
- Prometheus metrics: http://localhost:8000/metrics
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3000

Stop the services with:

```bash
docker compose --env-file week4/.env -f week4/docker-compose.yml down
```

## Run the API without Docker

Python 3.10 or newer is required. From the repository root:

```bash
python -m pip install -r week3/requirements.txt
uvicorn week3.app.main:app --reload
```

The local SQLite database is created automatically. Visit http://127.0.0.1:8000/docs.

## Tests

```bash
python -m pytest week3/tests -v
```

GitHub Actions also compiles the application, runs the API tests and builds the Docker image when relevant files change.

## Repository map

```text
TaskPilot/
├── week1/                       # Python CLI task manager
├── week2/                       # Library management system
├── week3/
│   ├── app/                     # FastAPI, models, schemas and JWT security
│   ├── tests/                   # API tests
│   └── docs/                    # SQL schema and system design
├── week4/
│   ├── web/                     # Browser client
│   ├── grafana/                 # Provisioned dashboard and datasource
│   ├── Dockerfile
│   ├── docker-compose.yml
│   ├── prometheus.yml
│   └── README.md                # Full setup and deployment guide
└── .github/workflows/           # CI pipeline
```

## Notes

This is an educational portfolio project. The Week 4 README explains the deployment setup, environment variables, monitoring endpoints and the additional hardening needed before a real production launch. Never commit your actual `.env` file or production secrets.
