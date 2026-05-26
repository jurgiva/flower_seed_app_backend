# Import the FastAPI app object from the main module to test that it starts up correctly
from api.main import app


# Smoke test to check that the application loads and important routes exist
def test_app_startup():
    # collect the routes from the app
    paths = {route.path for route in app.routes}

    assert app is not None, "FastAPI app should be created successfully"
    assert "/health" in paths, "Health check endpoint should be defined"
    assert "/seed-prices" in paths, "Seed prices endpoint should be defined"
    assert "/seed-prices/{seed_price_id}" in paths, "Seed price detail endpoint should be defined"
