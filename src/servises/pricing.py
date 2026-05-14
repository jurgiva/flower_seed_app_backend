# Calculate price per one gram of package size
def calculate_normalized_price(price: float, package_size_grams: float) -> float:
     if package_size_grams <= 0:
        raise ValueError("Package size in grams must be greater than zero.")
        
        return round(price / package_size_grams, 2)

# Convert normalized price to price category
def get_price_category(normalized_price: float) -> str:
    if normalized_price < 1:
        return "budget-friendly"
    elif normalized_price < 3:
        return "mid-range"
    else:
        return "premium"
