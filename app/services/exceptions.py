"""Domain exceptions raised by the service layer."""


class ServiceError(Exception):
    """Base class for all expected, user-facing service errors."""


class DuplicateError(ServiceError):
    """Raised when a uniqueness constraint would be violated."""


class NotFoundError(ServiceError):
    """Raised when a requested record does not exist."""


class AuthError(ServiceError):
    """Raised for authentication failures (bad credentials, taken username...)."""
