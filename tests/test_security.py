"""Unit tests for the security helpers and CSRF / injection protections."""

from app.security import (
    generate_csrf_token,
    hash_password,
    validate_csrf_token,
    verify_password,
)
from tests.conftest import csrf_token


def test_password_is_hashed_not_plaintext():
    hashed = hash_password("Password123")
    assert hashed != "Password123"
    assert hashed.startswith("$2")  # bcrypt prefix
    assert verify_password("Password123", hashed)
    assert not verify_password("wrong", hashed)


def test_verify_password_handles_garbage_hash():
    assert verify_password("x", "not-a-real-hash") is False


def test_csrf_token_round_trip():
    token = generate_csrf_token()
    assert validate_csrf_token(token, token)
    assert not validate_csrf_token(token, "different")
    assert not validate_csrf_token(None, token)
    assert not validate_csrf_token("tampered", token)


def test_post_without_csrf_is_rejected(client):
    response = client.post(
        "/register",
        data={"username": "x", "password": "Password123", "confirm_password": "Password123"},
    )
    # python-multipart returns 422 for the missing required field; either way it is blocked.
    assert response.status_code in (403, 422)


def test_sql_injection_payload_is_stored_literally(auth_client):
    """A classic injection string must be treated as data, never executed."""
    token = csrf_token(auth_client, "/customers")
    payload = "Robert'); DROP TABLE customers;--"
    auth_client.post(
        "/customers",
        data={
            "code": 9999,
            "name": payload,
            "phone": "9999999999",
            "start_year": 2020,
            "address": "Test",
            "csrf_token": token,
        },
    )
    # The table still exists and the value was stored verbatim.
    listing = auth_client.get("/api/v1/customers").json()
    assert any(c["name"] == payload for c in listing)
