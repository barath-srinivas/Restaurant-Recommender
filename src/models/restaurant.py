from enum import Enum

from pydantic import BaseModel, Field, field_validator


class BudgetTier(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class Restaurant(BaseModel):
    """Canonical restaurant record from ingested data."""

    id: str
    name: str
    location: str
    cuisine: str
    rating: float = Field(ge=0, le=5)
    cost: float = Field(gt=0)
    budget_tier: BudgetTier
    area: str | None = None
    url: str | None = None

    @field_validator("id", "name", "location", "cuisine", mode="before")
    @classmethod
    def strip_required_strings(cls, value: object) -> str:
        if value is None:
            raise ValueError("required field cannot be null")
        text = str(value).strip()
        if not text:
            raise ValueError("required field cannot be empty")
        return text

    @field_validator("budget_tier", mode="before")
    @classmethod
    def parse_budget_tier(cls, value: object) -> BudgetTier:
        if isinstance(value, BudgetTier):
            return value
        return BudgetTier(str(value).strip().lower())

    model_config = {"frozen": True}
