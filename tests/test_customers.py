"""Tests for customer CRUD, validation and search."""

from tests.conftest import csrf_token


def _add_customer(client, **overrides):
    data = {
        "code": 1001,
        "name": "Asha Verma",
        "phone": "9876543210",
        "start_year": 2020,
        "address": "Patna",
        "csrf_token": csrf_token(client, "/customers"),
    }
    data.update(overrides)
    return client.post("/customers", data=data, follow_redirects=False)


def test_create_customer(auth_client):
    response = _add_customer(auth_client)
    assert response.status_code == 303
    assert auth_client.get("/api/v1/customers").json()[0]["name"] == "Asha Verma"


def test_duplicate_code_rejected(auth_client):
    _add_customer(auth_client, code=2002)
    response = _add_customer(auth_client, code=2002, name="Other")
    assert response.status_code == 409
    assert "already exists" in response.text.lower()


def test_validation_error_on_bad_phone(auth_client):
    response = _add_customer(auth_client, phone="abc")
    assert response.status_code == 400
    assert "phone" in response.text.lower()


def test_validation_error_on_future_year(auth_client):
    response = _add_customer(auth_client, start_year=3000)
    assert response.status_code == 400


def test_search_filters_results(auth_client):
    _add_customer(auth_client, code=1, name="Findme Singh", address="Gaya")
    _add_customer(auth_client, code=2, name="Hidden Person", address="Ranchi")
    results = auth_client.get("/api/v1/customers", params={"q": "findme"}).json()
    assert len(results) == 1
    assert results[0]["name"] == "Findme Singh"


def test_delete_customer(auth_client):
    _add_customer(auth_client, code=77)
    customer_id = auth_client.get("/api/v1/customers").json()[0]["id"]
    token = csrf_token(auth_client, "/customers")
    response = auth_client.post(
        f"/customers/{customer_id}/delete",
        data={"csrf_token": token},
        follow_redirects=False,
    )
    assert response.status_code == 303
    assert auth_client.get("/api/v1/customers").json() == []
