"""Authentication schemas."""

import re

from pydantic import BaseModel, Field, field_validator, model_validator

_USERNAME_RE = re.compile(r"^[A-Za-z0-9_.]+$")


class Credentials(BaseModel):
    """Sign-in credentials."""

    username: str = Field(min_length=3, max_length=30)
    password: str = Field(min_length=1, max_length=128)

    @field_validator("username")
    @classmethod
    def _strip_username(cls, value: str) -> str:
        return value.strip()


class SignUp(BaseModel):
    """New-account registration with password confirmation."""

    username: str = Field(min_length=3, max_length=30)
    password: str = Field(min_length=8, max_length=128)
    confirm_password: str = Field(min_length=8, max_length=128)

    @field_validator("username")
    @classmethod
    def _validate_username(cls, value: str) -> str:
        value = value.strip()
        if not _USERNAME_RE.match(value):
            raise ValueError("Username may only contain letters, numbers, '.' and '_'.")
        return value

    @model_validator(mode="after")
    def _passwords_match(self) -> "SignUp":
        if self.password != self.confirm_password:
            raise ValueError("Passwords do not match.")
        return self
