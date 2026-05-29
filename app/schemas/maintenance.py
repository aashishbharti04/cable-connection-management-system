"""Maintenance record schemas."""

from pydantic import BaseModel, ConfigDict, Field, field_validator


class MaintenanceCreate(BaseModel):
    """Validated payload for creating a maintenance record."""

    code: int = Field(ge=1, le=10_000_000, description="Unique record code")
    name: str = Field(min_length=2, max_length=60)
    fees: int = Field(ge=0, le=1_000_000)
    rating: float = Field(ge=0, le=10)

    @field_validator("name")
    @classmethod
    def _strip(cls, value: str) -> str:
        return value.strip()

    @field_validator("rating")
    @classmethod
    def _round_rating(cls, value: float) -> float:
        return round(value, 1)


class MaintenanceOut(BaseModel):
    """Maintenance record returned by the JSON API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    code: int
    name: str
    fees: int
    rating: float
