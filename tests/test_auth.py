"""Tests for registration, login, logout and account deletion."""

from tests.conftest import csrf_token


def _register(client, username="tester", password="Password123"):
    token = csrf_token(client, "/register")
    return client.post(
        "/register",
        data={
            "username": username,
            "password": password,
            "confirm_password": password,
            "csrf_token": token,
        },
        follow_redirects=False,
    )


def test_register_and_redirect_to_dashboard(client):
    response = _register(client)
    assert response.status_code == 303
    assert response.headers["location"] == "/dashboard"


def test_register_rejects_mismatched_passwords(client):
    token = csrf_token(client, "/register")
    response = client.post(
        "/register",
        data={
            "username": "bob",
            "password": "Password123",
            "confirm_password": "Different123",
            "csrf_token": token,
        },
    )
    assert response.status_code == 400
    assert "match" in response.text.lower()


def test_duplicate_username_is_rejected(client):
    _register(client, "dupe")
    response = _register(client, "dupe")
    assert response.status_code == 400
    assert "taken" in response.text.lower()


def test_login_with_wrong_password_fails(client):
    _register(client, "alice")
    token = csrf_token(client, "/login")
    response = client.post(
        "/login",
        data={"username": "alice", "password": "nope", "csrf_token": token},
    )
    assert response.status_code == 401
    assert "invalid" in response.text.lower()


def test_login_success(client):
    _register(client, "carol")
    token = csrf_token(client, "/login")
    response = client.post(
        "/login",
        data={"username": "carol", "password": "Password123", "csrf_token": token},
        follow_redirects=False,
    )
    assert response.status_code == 303
    assert response.headers["location"] == "/dashboard"


def test_protected_route_redirects_anonymous(client):
    response = client.get("/dashboard", follow_redirects=False)
    assert response.status_code == 303
    assert response.headers["location"] == "/login"


def test_delete_account(auth_client):
    token = csrf_token(auth_client, "/account/delete")
    response = auth_client.post(
        "/account/delete",
        data={"password": "Password123", "csrf_token": token},
        follow_redirects=False,
    )
    assert response.status_code == 303
    # Session cleared -> dashboard now redirects to login.
    assert auth_client.get("/dashboard", follow_redirects=False).status_code == 303
