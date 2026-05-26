from decimal import Decimal

import pytest
from sqlalchemy.exc import IntegrityError

from db.models import SeedPrice


def make_seed_price(**overrides) -> SeedPrice:
    values = {
        "flower_name": "Sunflower",
        "brand": "GardenBloom",
        "shop_name": "SeedMarket",
        "package_size_grams": Decimal("10.00"),
        "price": Decimal("12.50"),
        "currency": "EUR",
        "status": "queued",
    }
    values.update(overrides)
    return SeedPrice(**values)


@pytest.mark.parametrize(
    "invalid_values",
    [
        {"price": Decimal("-1.00")},
        {"package_size_grams": Decimal("0.00")},
        {"currency": "EU"},
        {"status": "unknown"},
    ],
)
def test_database_rejects_invalid_seed_price_values(db_session, invalid_values):
    seed_price = make_seed_price(**invalid_values)
    db_session.add(seed_price)

    with pytest.raises(IntegrityError):
        db_session.commit()

    db_session.rollback()
