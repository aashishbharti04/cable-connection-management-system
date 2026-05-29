"""Tests for suggestion CRUD and validation."""

from tests.conftest import csrf_token


def _add_suggestion(client, **overrides):
    data = {
        "code": 3001,
        "name": "Ravi Kumar",
        "message": "Add more regional channels please.",
        "csrf_token": csrf_token(client, "/suggestions"),
    }
    data.update(overrides)
    return client.post("/suggestions", data=data, follow_redirects=False)


def test_create_suggestion(auth_client):
    assert _add_suggestion(auth_client).status_code == 303
    assert auth_client.get("/api/v1/suggestions").json()[0]["name"] == "Ravi Kumar"


def test_short_message_rejected(auth_client):
    assert _add_suggestion(auth_client, message="hi").status_code == 400


def test_health_endpoint_is_public(client):
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
