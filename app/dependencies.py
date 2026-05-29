"""Reusable FastAPI dependencies: authentication and CSRF protection."""

from fastapi import Depends, Form, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.security import generate_csrf_token, validate_csrf_token
from app.services import auth as auth_service


def ensure_csrf_token(request: Request) -> str:
    """Return the session CSRF token, creating one if needed."""
    token = request.session.get("csrf_token")
    if not token:
        token = generate_csrf_token()
        request.session["csrf_token"] = token
    return token


def verify_csrf(request: Request, csrf_token: str = Form(...)) -> None:
    """Dependency for POST routes: reject requests with a bad/missing CSRF token."""
    expected = request.session.get("csrf_token")
    if not validate_csrf_token(csrf_token, expected):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid CSRF token.")


def get_current_user(request: Request, db: Session = Depends(get_db)) -> User | None:
    """Return the logged-in :class:`User`, or ``None`` if anonymous."""
    username = request.session.get("username")
    if not username:
        return None
    return auth_service.get_user_by_username(db, username)


def require_user(request: Request, user: User | None = Depends(get_current_user)) -> User:
    """Dependency for protected routes. Redirects anonymous users to the login page."""
    if user is None:
        # Raising a redirect via exception keeps the handler signature clean.
        raise _redirect_to_login()
    return user


def _redirect_to_login() -> HTTPException:
    """Build a 303 redirect-as-exception to the login page."""
    exc = HTTPException(status_code=status.HTTP_303_SEE_OTHER)
    exc.headers = {"Location": "/login"}
    return exc


def login_user(request: Request, user: User) -> None:
    """Persist the authenticated user in the session and rotate the CSRF token."""
    request.session["username"] = user.username
    request.session["csrf_token"] = generate_csrf_token()


def logout_user(request: Request) -> None:
    """Clear the session."""
    request.session.clear()


__all__ = [
    "ensure_csrf_token",
    "verify_csrf",
    "get_current_user",
    "require_user",
    "login_user",
    "logout_user",
]
