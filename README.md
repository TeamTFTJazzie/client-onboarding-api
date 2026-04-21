# Client Onboarding API

A FastAPI service for onboarding clients and migrating billing data from source systems (Chargebee, Stripe) into a target database.

## Features

- **Client CRUD** — Create, Read, Update, Delete clients via REST API
- **ETL Migration Pipeline** — Extract from CSV, Transform schema, Load with PostgreSQL UPSERT
- **Idempotent Migrations** — migration_log table tracks processed records; safe to re-run
- **Reconciliation** — Automatic source vs target comparison after each migration
- **Docker** — One-command setup with docker-compose

## Tech Stack

Python 3.11 | FastAPI | SQLAlchemy | PostgreSQL | Docker

## Quick Start

```bash
# Docker (recommended)
docker-compose up --build
# API: http://localhost:8000
# Docs: http://localhost:8000/docs

# Run a migration
curl -X POST http://localhost:8000/migrations/run \
  -H "Content-Type: application/json" \
  -d '{"migration_name": "test_run", "source_file": "sample_data/chargebee_export.csv"}'
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /health | Health check |
| POST | /clients/ | Create client |
| GET | /clients/ | List clients (paginated) |
| GET | /clients/{id} | Get single client |
| PATCH | /clients/{id} | Update client |
| DELETE | /clients/{id} | Delete client |
| POST | /migrations/run | Trigger ETL migration |
