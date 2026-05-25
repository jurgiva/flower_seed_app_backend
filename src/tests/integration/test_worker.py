# Integration-style tests for Celery worker task logic.

# These tests call the Celery task function directly instead of running a real worker.
# This checks worker behavior without requiring Redis.
import pytest
from sqlalchemy.exc import OperationalError

from db.repository import SeedPriceRepository
from schemas.seed_price import SeedPriceCreate
from services.seed_price_service import SeedPriceService
from worker.tasks import process_seed_price


def test_process_seed_price_calculations(db_session, monkeypatch):
    repository = SeedPriceRepository(db_session)

    seed_price = repository.create_seed_price(
        SeedPriceCreate(
            flower_name="Sunflower",
            brand="GardenBloom",
            shop_name="SeedMarket",
            package_size_grams=10,
            price=12.5,
            currency="EUR",
        )
    )

    # make the task use the same test database as the test
    def fake_local_session():
        return db_session

    monkeypatch.setattr("worker.tasks.SessionLocal", fake_local_session)

    # Run the Celery task body directly.
    process_seed_price.run(seed_price.id)

    updated_seed_price = repository.get_by_id(seed_price.id)

    assert updated_seed_price is not None
    assert updated_seed_price.normalized_price == 1.25
    assert updated_seed_price.price_category == "mid-range"
    assert updated_seed_price.status == "done"
    assert updated_seed_price.processed_at is not None
    assert updated_seed_price.last_attempt_at is not None


def test_worker_marks_record_as_failed_after_processing_error(db_session, monkeypatch):
    repository = SeedPriceRepository(db_session)

    seed_price = repository.create_seed_price(
        SeedPriceCreate(
            flower_name="Sunflower",
            brand="GardenBloom",
            shop_name="SeedMarket",
            package_size_grams=10,
            price=12.5,
            currency="EUR",
        )
    )

    monkeypatch.setattr("worker.tasks.SessionLocal", lambda: db_session)

    def raise_processing_error(self, seed_price_id):
        raise ValueError("Calculation failed")

    monkeypatch.setattr(SeedPriceService, "process_seed_price", raise_processing_error)

    with pytest.raises(ValueError):
        process_seed_price.run(seed_price.id)

    updated_seed_price = repository.get_by_id(seed_price.id)

    assert updated_seed_price is not None
    assert updated_seed_price.status == "failed"
    assert updated_seed_price.error_message == "Calculation failed"


def test_worker_marks_record_as_retrying_after_temporary_error(db_session, monkeypatch):
    repository = SeedPriceRepository(db_session)

    seed_price = repository.create_seed_price(
        SeedPriceCreate(
            flower_name="Sunflower",
            brand="GardenBloom",
            shop_name="SeedMarket",
            package_size_grams=10,
            price=12.5,
            currency="EUR",
        )
    )

    monkeypatch.setattr("worker.tasks.SessionLocal", lambda: db_session)

    def raise_temporary_error(self, seed_price_id):
        raise OperationalError("temporary database error", None, None)

    monkeypatch.setattr(SeedPriceService, "process_seed_price", raise_temporary_error)

    with pytest.raises(OperationalError):
        process_seed_price.run(seed_price.id)

    updated_seed_price = repository.get_by_id(seed_price.id)

    assert updated_seed_price is not None
    assert updated_seed_price.status == "retrying"
    assert updated_seed_price.retry_count == 1
    assert updated_seed_price.error_message is not None
