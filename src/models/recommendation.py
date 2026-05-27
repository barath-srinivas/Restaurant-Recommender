from typing import Any

from pydantic import BaseModel, Field


class Recommendation(BaseModel):
    rank: int = Field(ge=1)
    restaurant_id: str
    name: str
    cuisine: str
    rating: float = Field(ge=0, le=5)
    estimated_cost: float = Field(gt=0)
    explanation: str
    image_url: str | None = None


class ResponseMetadata(BaseModel):
    candidate_count: int = Field(ge=0)
    filters_applied: dict[str, Any] = Field(default_factory=dict)
    model: str | None = None
    fallback: bool = False


class RecommendationResponse(BaseModel):
    recommendations: list[Recommendation] = Field(default_factory=list)
    summary: str | None = None
    metadata: ResponseMetadata
    hints: list[str] = Field(default_factory=list)
