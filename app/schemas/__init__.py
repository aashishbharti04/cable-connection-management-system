"""Pydantic schemas used for request validation and JSON responses."""

from app.schemas.auth import Credentials, SignUp
from app.schemas.customer import CustomerCreate, CustomerOut
from app.schemas.maintenance import MaintenanceCreate, MaintenanceOut
from app.schemas.suggestion import SuggestionCreate, SuggestionOut

__all__ = [
    "Credentials",
    "SignUp",
    "CustomerCreate",
    "CustomerOut",
    "MaintenanceCreate",
    "MaintenanceOut",
    "SuggestionCreate",
    "SuggestionOut",
]
