from pydantic import BaseModel, Field, field_validator

from src.models.restaurant import BudgetTier


class UserPreferences(BaseModel):
    """User input for restaurant recommendations."""

    location: str = Field(min_length=1, max_length=200)
    budget: BudgetTier
    cuisine: str = Field(min_length=1, max_length=200)
    min_rating: float = Field(ge=0, le=5, default=0)
    additional_preferences: str | None = Field(default=None, max_length=500)
    top_k: int = Field(default=5, ge=1, le=20)

    @field_validator("location", "cuisine", mode="before")
    @classmethod
    def strip_and_require(cls, value: object) -> str:
        if value is None:
            raise ValueError("field is required")
        text = str(value).strip()
        if not text:
            raise ValueError("field cannot be whitespace only")
        return text

    @field_validator("additional_preferences", mode="before")
    @classmethod
    def normalize_additional(cls, value: object | None) -> str | None:
        if value is None:
            return None
        text = str(value).strip()
        return text or None
