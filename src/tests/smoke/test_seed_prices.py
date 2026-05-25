# Smoke tests for seed price API routes.


def test_create_seed_price(client, celery_calls, seed_price_payload):
    response = client.post("/seed-prices", json=seed_price_payload)
    assert response.status_code == 201
    data = response.json()
    assert data["flower_name"] == "Sunflower"
    assert data["brand"] == "GardenBloom"
    assert data["shop_name"] == "SeedMarket"
    assert data["package_size_grams"] == "10.00"
    assert data["price"] == "12.50"
    assert data["currency"] == "EUR"

    # New records should start queued because Celery processing happens later.
    assert data["status"] == "queued"

    assert data["queued_at"] is not None

    # Celery enqueue should be called once.
    assert len(celery_calls) == 1


def test_return_all_seed_prices(client, seed_price_payload, celery_calls):
    # First create a seed price to ensure there is one to retrieve
    create_response = client.post("/seed-prices", json=seed_price_payload)
    assert create_response.status_code == 201

    response = client.get("/seed-prices")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["flower_name"] == "Sunflower"
    assert data[0]["package_size_grams"] == "10.00"


def test_get_seed_price_by_id(client, seed_price_payload, celery_calls):
    # First create a seed price to ensure there is one to retrieve
    create_response = client.post("/seed-prices", json=seed_price_payload)
    assert create_response.status_code == 201

    seed_price_id = create_response.json()["id"]

    response = client.get(f"/seed-prices/{seed_price_id}")

    assert response.status_code == 200
    assert response.json()["id"] == seed_price_id
    assert response.json()["flower_name"] == "Sunflower"


def test_update_seed_price(client, seed_price_payload, celery_calls):
    # First create a seed price to ensure there is one to update
    create_response = client.post("/seed-prices", json=seed_price_payload)
    assert create_response.status_code == 201

    seed_price_id = create_response.json()["id"]

    # Update the seed price with new values
    updated_payload = seed_price_payload.copy()
    updated_payload["price"] = 15.0
    updated_payload["package_size_grams"] = 20

    response = client.put(f"/seed-prices/{seed_price_id}", json=updated_payload)

    assert response.status_code == 200
    data = response.json()
    assert data["id"] == seed_price_id
    assert data["price"] == "15.00"
    assert data["package_size_grams"] == "20.00"

    assert data["status"] == "queued"
    assert data["queued_at"] is not None
    assert data["processed_at"] is None
    assert data["last_attempt_at"] is None
    assert data["retry_count"] == 0


def test_delete_seed_price(client, seed_price_payload, celery_calls):
    # First create a seed price to ensure there is one to delete
    create_response = client.post("/seed-prices", json=seed_price_payload)
    assert create_response.status_code == 201

    seed_price_id = create_response.json()["id"]

    response = client.delete(f"/seed-prices/{seed_price_id}")
    assert response.status_code == 204

    # Verify that the seed price is actually deleted
    get_response = client.get(f"/seed-prices/{seed_price_id}")
    assert get_response.status_code == 404


def test_get_missing_seed_price_returns_404(client):
    missing_id = "00000000-0000-0000-0000-000000000000"
    response = client.get(f"/seed-prices/{missing_id}")
    assert response.status_code == 404
    assert response.json()["detail"] == "Seed price not found"


def test_update_missing_seed_price_returns_404(client, seed_price_payload):
    missing_id = "00000000-0000-0000-0000-000000000000"
    response = client.put(f"/seed-prices/{missing_id}", json=seed_price_payload)
    assert response.status_code == 404
    assert response.json()["detail"] == "Seed price not found"


def test_delete_missing_seed_price_returns_404(client):
    missing_id = "00000000-0000-0000-0000-000000000000"
    response = client.delete(f"/seed-prices/{missing_id}")
    assert response.status_code == 404
    assert response.json()["detail"] == "Seed price not found"


def test_create_seed_price_with_invalid_data_returns_422(client):
    invalid_payload = {
        "flower_name": "Sunflower",
        "brand": "GardenBloom",
        "shop_name": "SeedMarket",
        # Missing package_size_grams and price fields
        "currency": "EUR",
    }
    response = client.post("/seed-prices", json=invalid_payload)
    assert response.status_code == 422  # Unprocessable Entity
