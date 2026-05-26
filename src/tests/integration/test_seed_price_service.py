# Integration tests for SeedPriceService.

# These tests use the real repository and test database,
# so they verify that service logic and database persistence work together.
import pytest

from db.repository import SeedPriceRepository
from schemas.seed_price import SeedPriceCreate
from services.seed_price_service import SeedPriceService
from worker.tasks import process_seed_price


def test_process_seed_price_updates_calculated_fields(db_session, celery_calls):

    repository = SeedPriceRepository(db_session)
    service = SeedPriceService(repository)

    # Create a seed price with known values.
    payload = SeedPriceCreate(
        flower_name="Sunflower",
        brand="GardenBloom",
        shop_name="SeedMarket",
        package_size_grams=10,
        price=12.5,
        currency="EUR",
    )
    seed_price = service.create(payload)

    # Process the seed price to calculate derived fields.
    processed_seed_price = service.process_seed_price(seed_price.id)

    # Verify that the calculated fields are correct.
    assert processed_seed_price is not None
    assert processed_seed_price.normalized_price == 1.25
    assert processed_seed_price.price_category == "mid-range"
    assert processed_seed_price.status == "done"
    assert processed_seed_price.processed_at is not None


def test_create_marks_record_as_enqueue_failed_when_queue_is_unavailable(db_session, monkeypatch):
    repository = SeedPriceRepository(db_session)
    service = SeedPriceService(repository)

    payload = SeedPriceCreate(
        flower_name="Sunflower",
        brand="GardenBloom",
        shop_name="SeedMarket",
        package_size_grams=10,
        price=12.5,
        currency="EUR",
    )

    def raise_queue_error(*args, **kwargs):
        raise ConnectionError("Redis unavailable")

    monkeypatch.setattr(process_seed_price, "apply_async", raise_queue_error)

    with pytest.raises(ConnectionError):
        service.create(payload)

    saved_seed_price = repository.return_all()[0]

    assert saved_seed_price.status == "enqueue_failed"
    assert saved_seed_price.error_message == "Redis unavailable"
