"""Authentication service: registration, login and account deletion."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import User
from app.security import hash_password, verify_password
from app.services.exceptions import AuthError


def get_user_by_username(db: Session, username: str) -> User | None:
    """Return the user with ``username`` or ``None``."""
    return db.scalar(select(User).where(User.username == username))


def register(db: Session, username: str, password: str) -> User:
    """Create a new account.

    Raises :class:`AuthError` if the username is already taken.
    """
    if get_user_by_username(db, username) is not None:
        raise AuthError("That username is already taken.")

    user = User(username=username, password_hash=hash_password(password))
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def authenticate(db: Session, username: str, password: str) -> User:
    """Verify credentials and return the user.

    Unlike the original code (which looked accounts up *by password*), this looks
    the user up by username and then verifies the bcrypt hash.
    """
    user = get_user_by_username(db, username)
    if user is None or not verify_password(password, user.password_hash):
        raise AuthError("Invalid username or password.")
    return user


def delete_account(db: Session, username: str, password: str) -> None:
    """Delete an account after re-verifying its credentials."""
    user = authenticate(db, username, password)
    db.delete(user)
    db.commit()
