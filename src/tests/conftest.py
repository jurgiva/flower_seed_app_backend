# Environment variables must be set before importing the app
# Settings must use the test database URL before application modules are imported.
import os

# The app uses a PostgreSQL database URL for testing
os.environ["DATABASE_URL"] = "postgresql+psycopg://postgres:postgres@localhost:5433/testdb"

# The app also uses a different log level for testing to reduce noise in test output
os.environ["LOG_LEVEL"] = "WARNING"

# Redis URL is still needed because app code imports Celery task modules.
os.environ["REDIS_URL"] = "redis://localhost:6379/0"

# Set debug to false to avoid extra logging during tests
os.environ["DEBUG"] = "false"


# Import pytest for testing and fixtures
import pytest

# import TestClient for testing FastAPI endpoints
from fastapi.testclient import TestClient

# Import SQLAlchemy tools for test database sessions
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Import FastAPI app after DATABASE_URL is set.
from api.main import app

# Importing the Base class for creating tables in the test database
from db.base import Base
from db.session import get_db

# Separate PostgreSQL test database.
# Tests should use app_test so they do not affect the real application database.
TEST_DATABASE_URL = "postgresql+psycopg://postgres:postgres@localhost:5433/testdb"

test_engine = create_engine(TEST_DATABASE_URL)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


# pytest fixture to set up the test database and provide a clean state for each test
@pytest.fixture(scope="function")
def db_session():

    # Create the database tables before each test
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)

    # Create a new database session for the test
    db = TestingSessionLocal()
    try:
        yield db  # Provide the session to the test
    finally:
        db.close()  # Close the session after the test is done

        # Remove tables after the test finishes
        Base.metadata.drop_all(bind=test_engine)


# pytest fixture to provide a test client for the FastAPI app
@pytest.fixture(scope="function")
def client(db_session):
    # Replace the normal get_db dependency with the test DB session
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    # Clean up the dependency override after the test
    app.dependency_overrides.clear()


@pytest.fixture(scope="function")
def seed_price_payload():
    # Shared valid payload for API tests.
    return {
        "flower_name": "Sunflower",
        "brand": "GardenBloom",
        "shop_name": "SeedMarket",
        "package_size_grams": 10,
        "price": 12.5,
        "currency": "EUR",
    }


@pytest.fixture(scope="function")
def celery_calls(monkeypatch):
    # Fixture to track calls to Celery tasks without executing them.
    calls = []

    # Fake Celery apply_async so API tests do not need Redis.
    def fake_apply_async(*args, **kwargs):
        calls.append({"args": args, "kwargs": kwargs})

    # Replace real Celery enqueue with fake function.
    monkeypatch.setattr("worker.tasks.process_seed_price.apply_async", fake_apply_async)
    return calls
