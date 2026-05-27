"""End-to-end tests for the recommendation pipeline (mocked Groq)."""

import json

import pytest

from src.llm.client import ChatMessage, LLMClient
from src.llm.recommendation_engine import RecommendationEngine
from src.models import BudgetTier, UserPreferences
from src.services.recommendation_service import RecommendationService


class MockLLMClient(LLMClient):
    def __init__(self, response: str) -> None:
        self._response = response
        self.model_name = "mock-groq-e2e"

    def complete(self, messages: list[ChatMessage]) -> str:
        return self._response


class TestE2EPipeline:
    def test_full_pipeline_mocked_groq(self, filter_store):
        alpha_id = "https://zomato.com/a"
        payload = {
            "recommendations": [
                {
                    "restaurant_id": alpha_id,
                    "rank": 1,
                    "explanation": "Best Italian in Bangalore for your budget.",
                }
            ],
            "summary": "Alpha stands out.",
        }

        def engine_factory():
            return RecommendationEngine(client=MockLLMClient(json.dumps(payload)))

        service = RecommendationService(store=filter_store, engine_factory=engine_factory)
        prefs = UserPreferences(
            location="Bangalore",
            budget=BudgetTier.LOW,
            cuisine="Italian",
            min_rating=4.0,
            top_k=1,
        )

        response = service.recommend(prefs)

        assert response.recommendations
        rec = response.recommendations[0]
        assert rec.name == "Alpha"
        assert rec.cuisine
        assert rec.rating >= 4.0
        assert rec.estimated_cost > 0
        assert rec.explanation
        assert response.metadata.candidate_count > 0
        assert response.metadata.filters_applied["cuisine"] == "Italian"
        assert response.metadata.fallback is False

    def test_e2e_empty_filters_no_llm(self, filter_store):
        called = False

        def engine_factory():
            nonlocal called
            called = True
            raise AssertionError("LLM should not be invoked")

        service = RecommendationService(store=filter_store, engine_factory=engine_factory)
        response = service.recommend(
            UserPreferences(
                location="NonexistentCity",
                budget=BudgetTier.HIGH,
                cuisine="Sushi",
            )
        )

        assert not response.recommendations
        assert response.hints
        assert response.metadata.candidate_count == 0
        assert called is False
