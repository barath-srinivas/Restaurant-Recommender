"""REST API routes for the recommendation service."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from src.api.deps import get_cached_recommendation_service
from src.models import UserPreferences
from src.models.recommendation import RecommendationResponse
from src.services.recommendation_service import RecommendationService

router = APIRouter(prefix="/api", tags=["recommendations"])


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/metadata")
def metadata(
    service: RecommendationService = Depends(get_cached_recommendation_service),
) -> dict[str, int]:
    areas = service.store.get_areas()
    return {
        "restaurant_count": service.store.count(),
        "area_count": len(areas),
    }


@router.get("/areas")
def list_areas(
    service: RecommendationService = Depends(get_cached_recommendation_service),
) -> dict[str, list[str]]:
    return {"areas": service.store.get_areas()}


@router.post("/recommend", response_model=RecommendationResponse)
def recommend(
    preferences: UserPreferences,
    service: RecommendationService = Depends(get_cached_recommendation_service),
) -> RecommendationResponse:
    try:
        return service.recommend(preferences)
    except FileNotFoundError as exc:
        raise HTTPException(
            status_code=503,
            detail="Restaurant data not loaded. Run `python -m src.main ingest` first.",
        ) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Recommendation request failed. Please try again.",
        ) from exc
