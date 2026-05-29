"""Tests for maintenance record CRUD and validation."""

from tests.conftest import csrf_token


def _add_record(client, **overrides):
    data = {
        "code": 2001,
        "name": "Premium HD",
        "fees": 350,
        "rating": 8.5,
        "csrf_token": csrf_token(client, "/maintenance"),
    }
    data.update(overrides)
    return client.post("/maintenance", data=data, follow_redirects=False)


def test_create_record(auth_client):
    assert _add_record(auth_client).status_code == 303
    record = auth_client.get("/api/v1/maintenance").json()[0]
    assert record["name"] == "Premium HD"
    assert record["rating"] == 8.5


def test_rating_out_of_range_rejected(auth_client):
    assert _add_record(auth_client, rating=15).status_code == 400


def test_stats_reflect_records(auth_client):
    _add_record(auth_client, code=1, fees=100, rating=4)
    _add_record(auth_client, code=2, fees=300, rating=8)
    stats = auth_client.get("/api/v1/stats").json()
    assert stats["maintenance_records"] == 2
    assert stats["total_fees"] == 400
    assert stats["average_rating"] == 6.0
