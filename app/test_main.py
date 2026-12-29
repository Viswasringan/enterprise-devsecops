from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_health_probes():
    assert client.get("/health/live").status_code == 200
    assert client.get("/health/ready").status_code == 200


def test_security_headers():
    res = client.get("/api/v1/items")
    assert res.status_code == 200
    assert res.headers["X-Content-Type-Options"] == "nosniff"
    assert res.headers["X-Frame-Options"] == "DENY"


def test_create_and_fetch_item():
    res = client.post("/api/v1/items", json={"name": "YubiKey 5", "price": 55.0})
    assert res.status_code == 201
    item_id = res.json()["id"]
    assert client.get(f"/api/v1/items/{item_id}").status_code == 200


def test_invalid_input_rejected():
    res = client.post("/api/v1/items", json={"name": "<script>alert(1)</script>", "price": -5})
    assert res.status_code == 422
