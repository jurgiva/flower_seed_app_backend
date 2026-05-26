# Flower Seed App Backend

Backend service for storing flower seed prices, processing them in the background with Celery,
and exposing results through FastAPI.

## Current scope

This project currently supports:
- `GET /health`
- `POST /seed-prices`
- `GET /seed-prices`
- `GET /seed-prices/{seed_price_id}`
- `PUT /seed-prices/{seed_price_id}`
- `DELETE /seed-prices/{seed_price_id}`
- background price processing with `Celery` + `Redis`
- PostgreSQL in Docker Compose
- processing lifecycle fields such as `status`, `error_message`, and `retry_count`
- pytest-based unit, smoke, and integration tests
- `Ruff` and `pre-commit` checks for code quality

## Tech Stack

- `FastAPI` for the HTTP API
- `Python 3.14` in the Docker API and worker images
- `SQLAlchemy` for ORM/database access
- `PostgreSQL` as the main database
- `Celery` as the worker system
- `Redis` as the message broker
- `Pydantic` for request and response validation
- `psycopg` as the PostgreSQL driver
- `pytest` for tests
- `Ruff` + `pre-commit` for linting and formatting checks
- `Docker Compose` for containerized execution

## Getting Started

### Requirements

Install the following tools before running the project:

- `Docker`
- `Docker Compose`

### Run with Docker

Clone the repository and start all services:

```bash
docker compose up --build
```

The following services will start:

- API server: http://localhost:8001
- PostgreSQL database
- Redis broker
- Celery worker

Open the interactive API documentation:

- Swagger UI: http://localhost:8001/docs

Check that the API is running:

```bash
curl http://localhost:8001/health
```

Expected response:

```json
{
  "status": "ok"
}
```

### Stop the Application

```bash
docker compose down
```

### Running Locally

To run the API locally while using PostgreSQL and Redis from Docker:

```bash
docker compose up postgres redis -d
source .venv/bin/activate
uvicorn api.main:app --app-dir src --reload --port 8001
```

In another terminal, start the Celery worker:

```bash
source .venv/bin/activate
celery -A worker.tasks worker --loglevel=debug
```

### Environment Variables

The application supports the following environment variables:

| Variable | Description | Default |
| --- | --- | --- |
| `APP_NAME` | Application name | `Flower Seed Price App` |
| `DEBUG` | Enable debug mode | `true` |
| `LOG_LEVEL` | Application log level | `INFO` |
| `DATABASE_URL` | PostgreSQL connection URL | `postgresql+psycopg://postgres:postgres@localhost:5433/flower_seed_app` |
| `REDIS_URL` | Redis connection URL | `redis://localhost:6379/0` |

### API Endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/health` | Check application health |
| `POST` | `/seed-prices` | Create a seed price record |
| `GET` | `/seed-prices` | List all seed price records |
| `GET` | `/seed-prices/{seed_price_id}` | Get one seed price record |
| `PUT` | `/seed-prices/{seed_price_id}` | Update a seed price record |
| `DELETE` | `/seed-prices/{seed_price_id}` | Delete a seed price record |

### Postman Collection

A Postman collection for testing the API is included in
`postman/flower_seeds_app.postman_collection.json`.

The collection uses the `url` variable with the default value `localhost:8001`.

### Example Request

Create a flower seed price record:

```bash
curl -X POST http://localhost:8001/seed-prices \
  -H "Content-Type: application/json" \
  -d '{
    "flower_name": "Sunflower",
    "brand": "Garden Seeds",
    "package_size_grams": 20,
    "shop_name": "Flower Shop",
    "price": 4.99,
    "currency": "EUR"
  }'
```

Example response fields include:

```json
{
  "id": "generated-uuid",
  "flower_name": "Sunflower",
  "brand": "Garden Seeds",
  "package_size_grams": "20.00",
  "shop_name": "Flower Shop",
  "price": "4.99",
  "currency": "EUR",
  "normalized_price": null,
  "price_category": null,
  "status": "queued",
  "error_message": null,
  "retry_count": 0,
  "queued_at": "timestamp",
  "processed_at": null,
  "last_attempt_at": null
}
```

After background processing, `normalized_price`, `price_category`, and processing status fields are updated.

### Background Processing

When a new seed price is created, the application queues a Celery task.
The worker:

- Calculates normalized price per gram
- Assigns a price category
- Updates the processing status
- Retries temporary failures

Possible status values include:

- `queued`
- `processing`
- `done`
- `retrying`
- `failed`
- `enqueue_failed`

### Running Tests

Start PostgreSQL and create the test database:

```bash
docker compose up postgres -d
docker compose exec postgres createdb -U postgres testdb
```

The `createdb` command is required only once for each new PostgreSQL Docker volume. If `testdb` already exists, continue with the test command below.

Activate the virtual environment and run:

```bash
source .venv/bin/activate
pytest
```

### Code Quality

Run Ruff checks:

```bash
ruff check .
ruff format --check .
```

Run pre-commit checks:

```bash
pre-commit run --all-files
```

## Project Structure

```text
postman/          # Postman collection for testing API endpoints
└── flower_seeds_app.postman_collection.json
src/
├── api/          # FastAPI application and routes
├── core/         # Configuration and logging
├── db/           # Database models, sessions, and repositories
├── schemas/      # Request and response models
├── services/     # Business logic
├── worker/       # Celery tasks and broker configuration
└── tests/        # Unit, smoke, and integration tests
```
