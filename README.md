# Two-Tier Web App (Flask + MySQL)

A small two-tier web application with a Flask frontend and a MySQL backend, containerized with Docker Compose and built/deployed via a Jenkins pipeline.

## Overview

- **Web tier:** Flask app that records and displays page visits
- **Data tier:** MySQL 8.0 with persistent storage
- **Containerization:** Docker multi-stage image + Docker Compose
- **CI/CD:** Jenkins Declarative Pipeline (`Jenkinsfile`)
- **IaC:** Terraform provisioning an S3 bucket against the Floci AWS emulator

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

Terraform -> Floci (AWS emulator, localhost:4566) -> S3 bucket
```

```text
                        +----------------------------+
                        |        GitHub repo         |
                        +-------------+--------------+
                                      |
                                      v
                        +----------------------------+
                        |      Jenkins Pipeline      |
                        |  checkout -> lint -> build |
                        |  -> deploy -> health check |
                        +-------------+--------------+
                                      |
                    +-----------------+-----------------+
                    |                                   |
                    v                                   v
        +---------------------+             +----------------------+
        |   web (Flask)       |             |   db (MySQL 8.0)     |
        |   :5000             |<--- app ----|   :3306 (internal)   |
        |                     |   network   |                      |
        +---------------------+             +----------------------+

        Terraform -----> Floci :4566 -----> S3 bucket
                                      (my-two-tier-app-bucket)
```

## Tech Stack

- Python 3.11, Flask 3.0, PyMySQL
- MySQL 8.0
- Docker / Docker Compose
- Jenkins
- Terraform + Floci (AWS emulator)

## Project Structure

```text
.
├── app/
│   ├── app.py              # Flask app (routes: /, /health)
│   ├── requirements.txt
│   ├── db/init.sql         # SQL init script (copy)
│   └── templates/
│       ├── index.html
│       └── datetime.html
├── db/
│   └── init.sql            # DB init script mounted by Compose
├── docker/
│   ├── Dockerfile          # Multi-stage web image
│   ├── docker-compose.yml  # Web + DB services
│   └── .dockerignore
├── terraform/
│   ├── main.tf             # AWS provider (Floci) + S3 bucket
│   └── .terraform.lock.hcl # Provider lock file
├── docs/                   # Screenshots/diagrams (optional)
├── Jenkinsfile             # CI/CD pipeline
├── .env.example            # Example environment variables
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

## Infrastructure (Terraform + Floci)

`terraform/main.tf` provisions an S3 bucket (`my-two-tier-app-bucket`) using the
AWS provider, pointed at the **Floci** AWS emulator running locally on
`http://localhost:4566`. No real AWS account is required — the provider uses
dummy credentials (`test`/`test`) and skips credential/metadata validation.

### Prerequisites

- Terraform >= 1.0
- Floci running locally on `http://localhost:4566`

### Usage

```bash
cd terraform
terraform init
terraform plan
terraform apply      # create the bucket
terraform destroy    # tear everything down
```

### Verify

```bash
# list buckets against the emulator (awscli pointed at Floci)
aws --endpoint-url=http://localhost:4566 s3 ls
```

> Note: This configuration is intended for **local development against Floci only**.
> The state file is stored locally — add `terraform.tfstate*` and `.terraform/`
> to `.gitignore` before committing.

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

### Jenkins CI/CD

- Add automated tests (pytest) and fail the pipeline on test failures
- Run the pipeline inside Docker (so Jenkins needs no host Docker/Python install)
- Build and push the image to a registry (Docker Hub / GHCR) instead of only local tags
- Add pipeline stages for Terraform (`fmt`, `validate`, `plan`, `apply` against Floci)
- Parallelize lint/test/build stages and add build caching
- Add Slack/email notifications and a manual `Deploy` approval gate for production

### Infrastructure as Code (IaC)

- Move Terraform state to a remote backend (S3 + DynamoDB locking on Floci)
- Parameterize the config (`region`, `bucket`, endpoints) via variables and `.tfvars`
- Split config into reusable modules (`network`, `storage`, `compute`)
- Provision the full stack (EC2/ECS, networking, RDS) instead of just an S3 bucket
- Add `terraform fmt`/`validate`/`plan` checks to the Jenkins pipeline
- Adopt a workflow that mirrors real AWS (swap Floci endpoint for real AWS credentials)

## License

MIT License - see [LICENSE](LICENSE).
