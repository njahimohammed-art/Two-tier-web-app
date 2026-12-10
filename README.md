# Two-Tier Web App (Flask + MySQL)

A small two-tier web application with a Flask frontend and a MySQL backend, containerized with Docker Compose and built/deployed via a Jenkins pipeline.

## Overview

- **Web tier:** Flask app that records and displays page visits
- **Data tier:** MySQL 8.0 with persistent storage
- **Containerization:** Docker multi-stage image + Docker Compose
- **CI/CD:** Jenkins Declarative Pipeline (`Jenkinsfile`)

## Architecture

```text
GitHub -> Jenkins Pipeline -> Docker Compose
                                 |
                    +------------+------------+
                    |                         |
              web (Flask)               db (MySQL)
              localhost:5000            port 3306
                    |                         |
                    +-------- app-network ----+
```

## Tech Stack

- Python 3.11, Flask 3.0, PyMySQL
- MySQL 8.0
- Docker / Docker Compose
- Jenkins

## Project Structure

```text
.
├── app/
│   ├── app.py              # Flask app (routes: /, /health)
│   ├── requirements.txt
│   ├── db/init.sql         # SQL init script (copy)
│   └── templates/
│       └── index.html
├── db/
│   └── init.sql            # DB init script mounted by Compose
├── docker/
│   ├── Dockerfile          # Multi-stage web image
│   ├── docker-compose.yml  # Web + DB services
│   └── .dockerignore
├── docs/                   # Screenshots/diagrams (optional)
├── Jenkinsfile             # CI/CD pipeline
├── .gitignore
├── LICENSE
└── README.md
```

## Getting Started

### Prerequisites

- Docker and Docker Compose
- Git

### Run locally

```bash
git clone https://github.com/njahimohammed-art/Two-tier-web-app.git
cd Two-tier-web-app/docker
docker compose up -d --build
```

Then open `http://localhost:5000`.

### Verify

```bash
curl http://localhost:5000/health
docker compose ps
docker compose logs -f web
```

### Stop

```bash
docker compose down        # stop containers
docker compose down -v     # also remove the database volume
```

## Configuration

The web service is configured via environment variables (set in `docker/docker-compose.yml` / `docker/Dockerfile`):

| Variable | Default | Description |
|---|---|---|
| `DB_HOST` | `db` | MySQL host (Compose service name) |
| `DB_PORT` | `3306` | MySQL port |
| `DB_NAME` | `myapp` | Database name |
| `DB_USER` | `appuser` | Database user |
| `DB_PASSWORD` | `apppass` | Database password |

> Note: Update credentials before using outside local development.

## CI/CD (Jenkins)

`Jenkinsfile` defines a declarative pipeline with these stages:

1. **Checkout** – pull source from SCM
2. **Verify Project Structure** – confirm required files exist
3. **Lint Python** – `python -m py_compile app.py` in a container
4. **Build Docker Image** – build and tag the web image
5. **Deploy with Docker Compose** – `docker compose up -d --build`
6. **Health Check** – poll `http://localhost:5000/health`

### Jenkins prerequisites

- Jenkins with Docker access (the `jenkins` user must be able to use `/var/run/docker.sock`)
- Docker and Docker Compose installed on the agent

## Notes / Troubleshooting

- **DB not ready on startup:** Compose uses a MySQL healthcheck and `depends_on: condition: service_healthy`; the app also retries connections.
- **Data persistence:** MySQL data is stored in the named `db_data` volume.
- **DB init script:** `db/init.sql` is mounted to `/docker-entrypoint-initdb.d/` and runs on first database initialization.

## Future Improvements

- Add automated tests (pytest)
- Add a reverse proxy / HTTPS
- Add monitoring (Prometheus + Grafana)
- Provision infrastructure with Terraform

## License

MIT License - see [LICENSE](LICENSE).
