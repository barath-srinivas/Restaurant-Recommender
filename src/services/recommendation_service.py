"""Application orchestration: filter → LLM → recommendation response."""

from __future__ import annotations

import logging
from typing import Callable

from src.app.bootstrap import get_app_context
from src.filtering.filter_service import FilterService
from src.llm.recommendation_engine import RecommendationEngine
from src.models.preferences import UserPreferences
from src.models.recommendation import RecommendationResponse, ResponseMetadata
from src.storage.restaurant_store import RestaurantStore

logger = logging.getLogger(__name__)


class RecommendationService:
    """
    Single entry point for the recommendation pipeline.

    validate (Pydantic) → filter → empty short-circuit OR Groq rank → response
    """

    def __init__(
        self,
        store: RestaurantStore,
        filter_service: FilterService | None = None,
        engine_factory: Callable[[], RecommendationEngine] | None = None,
    ) -> None:
        self._store = store
        self._filter = filter_service or FilterService(store)
        self._engine_factory = engine_factory or RecommendationEngine
        self._engine: RecommendationEngine | None = None

    @property
    def store(self) -> RestaurantStore:
        return self._store

    def _get_engine(self) -> RecommendationEngine:
        if self._engine is None:
            self._engine = self._engine_factory()
        return self._engine

    def recommend(self, preferences: UserPreferences) -> RecommendationResponse:
        """
        Run the full backend recommendation flow.

        UserPreferences are validated on construction (Pydantic).
        """
        filters_applied = {
            "location": preferences.location,
            "budget": preferences.budget.value,
            "cuisine": preferences.cuisine,
            "min_rating": preferences.min_rating,
        }
        if preferences.additional_preferences:
            filters_applied["additional_preferences"] = preferences.additional_preferences

        logger.info(
            "Recommend request: location=%s cuisine=%s budget=%s min_rating=%s top_k=%s",
            preferences.location,
            preferences.cuisine,
            preferences.budget.value,
            preferences.min_rating,
            preferences.top_k,
        )

        filter_result = self._filter.filter(preferences)

        if filter_result.is_empty:
            logger.info("No candidates after filter; skipping Groq call")
            return RecommendationResponse(
                recommendations=[],
                summary=None,
                hints=filter_result.hints,
                metadata=ResponseMetadata(
                    candidate_count=0,
                    filters_applied=filters_applied,
                    model=None,
                    fallback=False,
                ),
            )

        response = self._get_engine().rank_and_explain(
            filter_result.candidates,
            preferences,
        )
        # Ensure orchestrator-level metadata is consistent
        response.metadata.filters_applied = filters_applied
        response.metadata.candidate_count = len(filter_result.candidates)
        return response


def get_recommendation_service(*, auto_ingest: bool = False) -> RecommendationService:
    """Build service using the process-wide store singleton."""
    store = get_app_context().get_store(auto_ingest=auto_ingest)
    return RecommendationService(store)
