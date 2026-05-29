"""Security helpers: password hashing and CSRF protection.

The original project stored passwords in plain text and looked accounts up *by
password*. Here passwords are hashed with bcrypt and never stored or compared in
plain text, and every state-changing form is protected with a signed CSRF token.
"""

import hmac
import secrets

import bcrypt
from itsdangerous import BadSignature, URLSafeSerializer

from app.config import settings

_CSRF_SALT = "csrf-token"
_serializer = URLSafeSerializer(settings.secret_key, salt=_CSRF_SALT)


# --------------------------------------------------------------------------- #
# Passwords
# --------------------------------------------------------------------------- #
def hash_password(password: str) -> str:
    """Return a bcrypt hash for ``password``."""
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    """Check ``password`` against a stored bcrypt ``password_hash``."""
    try:
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
    except (ValueError, TypeError):
        return False


# --------------------------------------------------------------------------- #
# CSRF tokens
# --------------------------------------------------------------------------- #
def generate_csrf_token() -> str:
    """Create a new signed CSRF token."""
    return _serializer.dumps(secrets.token_urlsafe(16))


def validate_csrf_token(token: str | None, expected: str | None) -> bool:
    """Validate a submitted CSRF ``token`` against the one stored in the session."""
    if not token or not expected:
        return False
    try:
        _serializer.loads(token)
    except BadSignature:
        return False
    # Constant-time comparison against the session-bound token.
    return hmac.compare_digest(token, expected)
