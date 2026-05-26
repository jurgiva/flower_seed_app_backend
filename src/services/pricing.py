from decimal import ROUND_HALF_UP, Decimal


def calculate_normalized_price(price: Decimal, package_size_grams: Decimal) -> Decimal:
    if package_size_grams <= 0:
        raise ValueError("Package size in grams must be greater than zero.")

    return (price / package_size_grams).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def get_price_category(normalized_price: Decimal) -> str:
    if normalized_price < Decimal("1.00"):
        return "budget-friendly"
    if normalized_price < Decimal("3.00"):
        return "mid-range"
    return "premium"
