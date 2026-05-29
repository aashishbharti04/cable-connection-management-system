"""Shared pytest fixtures.

The whole application is pointed at a throwaway SQLite file (configured *before*
the app is imported) so tests never touch a real database.
"""

import os
import re
import tempfile

# Configure the environment before any app module is imported.
_fd, _path = tempfile.mkstemp(suffix=".db")
os.close(_fd)
os.environ.setdefault("DATABASE_URL", "sqlite:///" + _path.replace(os.sep, "/"))
os.environ.setdefault("SECRET_KEY", "test-secret-key-for-pytest-only-0123456789")
os.environ.setdefault("DEBUG", "true")
os.environ.setdefault("ENVIRONMENT", "development")

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.database import Base, engine  # noqa: E402
from app.main import app  # noqa: E402

_CSRF_RE = re.compile(r'name="csrf_token" value="([^"]+)"')


@pytest.fixture
def client():
    """A TestClient backed by a fresh schema for every test."""
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    with TestClient(app) as test_client:
        yield test_client
    Base.metadata.drop_all(bind=engine)


def csrf_token(client: TestClient, path: str) -> str:
    """Extract the CSRF token rendered on ``path``."""
    match = _CSRF_RE.search(client.get(path).text)
    assert match, f"No CSRF token found on {path}"
    return match.group(1)


@pytest.fixture
def auth_client(client: TestClient):
    """A client with a registered, logged-in user."""
    token = csrf_token(client, "/register")
    client.post(
        "/register",
        data={
            "username": "tester",
            "password": "Password123",
            "confirm_password": "Password123",
            "csrf_token": token,
        },
    )
    return client
