from pydantic import BaseModel, Field

from src.models.restaurant import Restaurant


class FilterResult(BaseModel):
    """Output of the deterministic filter step (pre-LLM)."""

    candidates: list[Restaurant] = Field(default_factory=list)
    hints: list[str] = Field(default_factory=list)

    @property
    def is_empty(self) -> bool:
        return len(self.candidates) == 0
