"""FastAPI dependencies."""

from __future__ import annotations

from functools import lru_cache

from src.config import settings
from src.services.recommendation_service import RecommendationService, get_recommendation_service


@lru_cache(maxsize=1)
def get_cached_recommendation_service() -> RecommendationService:
    return get_recommendation_service(auto_ingest=settings.auto_ingest_if_missing)
