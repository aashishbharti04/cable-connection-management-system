"""Suggestion schemas."""

from pydantic import BaseModel, ConfigDict, Field, field_validator


class SuggestionCreate(BaseModel):
    """Validated payload for creating a suggestion."""

    code: int = Field(ge=1, le=10_000_000, description="Unique suggestion code")
    name: str = Field(min_length=2, max_length=60)
    message: str = Field(min_length=3, max_length=500)

    @field_validator("name", "message")
    @classmethod
    def _strip(cls, value: str) -> str:
        return value.strip()


class SuggestionOut(BaseModel):
    """Suggestion returned by the JSON API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    code: int
    name: str
    message: str
