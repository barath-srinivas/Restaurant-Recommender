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


@router.get("/ready")
def ready() -> dict[str, object]:
    """Report whether restaurant parquet is loaded (for deploy debugging)."""
    from src.config import settings

    parquet = settings.parquet_path
    if not parquet.exists():
        return {
            "status": "unavailable",
            "data_loaded": False,
            "parquet_path": str(parquet),
            "hint": "Set AUTO_INGEST_IF_MISSING=true or run python -m src.main ingest --force",
        }
    try:
        service = get_cached_recommendation_service()
        count = service.store.count()
        return {
            "status": "ok",
            "data_loaded": True,
            "parquet_path": str(parquet),
            "restaurant_count": count,
            "area_count": len(service.store.get_areas()),
        }
    except Exception as exc:
        return {
            "status": "error",
            "data_loaded": False,
            "parquet_path": str(parquet),
            "detail": str(exc),
        }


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
            detail="Restaurant data not loaded. Run `python -m src.main ingest` on Railway.",
        ) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Recommendation request failed. Please try again.",
        ) from exc
