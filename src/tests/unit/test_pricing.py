# pytest is used to check expected exceptions.
from decimal import Decimal

import pytest

# Import business logic
from services.pricing import calculate_normalized_price, get_price_category


# unit test: check normalized price calculation
def test_calculate_normalized_price():
    price = Decimal("12.5")
    package_size = Decimal("10")
    expected_normalized_price = Decimal("1.25")

    normalized_price = calculate_normalized_price(price, package_size)

    assert normalized_price == expected_normalized_price


# unit test: check price category calculation
def test_get_price_category():
    normalized_price = Decimal("1.25")
    expected_price_category = "mid-range"

    price_category = get_price_category(normalized_price)

    assert price_category == expected_price_category


# unit test: result is rounded to 2 decimal places.
def test_calculate_normalized_price_rounds_to_two_decimals():
    result = calculate_normalized_price(price=Decimal("10"), package_size_grams=Decimal("3"))

    assert result == Decimal("3.33")


# unit test: Package size in grams must be greater than zero.
def test_calculate_normalized_price_rejects_zero_package_size():
    with pytest.raises(ValueError):
        calculate_normalized_price(price=Decimal("3.50"), package_size_grams=Decimal("0"))
