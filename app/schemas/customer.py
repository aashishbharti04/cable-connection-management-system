"""Customer schemas."""

import re
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

_PHONE_RE = re.compile(r"^[0-9+\-\s]{7,20}$")
_CURRENT_YEAR = datetime.now().year


class CustomerCreate(BaseModel):
    """Validated payload for creating a customer."""

    code: int = Field(ge=1, le=10_000_000, description="Unique customer code")
    name: str = Field(min_length=2, max_length=60)
    phone: str = Field(min_length=7, max_length=20)
    start_year: int = Field(ge=1950, le=_CURRENT_YEAR)
    address: str = Field(min_length=2, max_length=200)

    @field_validator("name", "address")
    @classmethod
    def _strip(cls, value: str) -> str:
        return value.strip()

    @field_validator("phone")
    @classmethod
    def _validate_phone(cls, value: str) -> str:
        value = value.strip()
        if not _PHONE_RE.match(value):
            raise ValueError("Enter a valid phone number (7-20 digits).")
        return value


class CustomerOut(BaseModel):
    """Customer representation returned by the JSON API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    code: int
    name: str
    phone: str
    start_year: int
    address: str
