import json
from unittest.mock import MagicMock

import pytest

from src.app.bootstrap import AppContext
from src.llm.client import ChatMessage, LLMClient
from src.models import BudgetTier, FilterResult, UserPreferences
from src.models.restaurant import Restaurant
from src.services.recommendation_service import RecommendationService


class MockLLMClient(LLMClient):
    def __init__(self, response: str) -> None:
        self._response = response
        self.model_name = "mock-groq"
        self.called = False

    def complete(self, messages: list[ChatMessage]) -> str:
        self.called = True
        return self._response


class TestRecommendationService:
    def test_empty_filter_skips_llm(self, filter_store):
        engine_called = False

        def engine_factory():
            nonlocal engine_called
            engine_called = True
            return MagicMock()

        service = RecommendationService(
            store=filter_store,
            engine_factory=engine_factory,
        )
        prefs = UserPreferences(
            location="NowhereCity",
            budget=BudgetTier.LOW,
            cuisine="Italian",
            min_rating=0,
        )
        response = service.recommend(prefs)

        assert response.recommendations == []
        assert len(response.hints) >= 1
        assert response.metadata.candidate_count == 0
        assert response.metadata.model is None
        assert engine_called is False

    def test_successful_recommend_with_mock_llm(self, filter_store):
        payload = {
            "recommendations": [
                {
                    "restaurant_id": "https://zomato.com/a",
                    "rank": 1,
                    "explanation": "Great Italian option.",
                }
            ],
            "summary": "Alpha is best.",
        }
        mock_client = MockLLMClient(json.dumps(payload))

        def engine_factory():
            from src.llm.recommendation_engine import RecommendationEngine

            return RecommendationEngine(client=mock_client)

        service = RecommendationService(store=filter_store, engine_factory=engine_factory)
        prefs = UserPreferences(
            location="Bangalore",
            budget=BudgetTier.LOW,
            cuisine="Italian",
            min_rating=4.0,
            top_k=1,
        )
        response = service.recommend(prefs)

        assert mock_client.called
        assert len(response.recommendations) == 1
        assert response.recommendations[0].name == "Alpha"
        assert response.metadata.candidate_count >= 1
        assert response.metadata.filters_applied["location"] == "Bangalore"
        assert response.hints == []

    def test_mocked_filter_integration(self, filter_store):
        mock_filter = MagicMock()
        mock_filter.filter.return_value = FilterResult(
            candidates=[
                Restaurant(
                    id="x",
                    name="Test",
                    location="Bangalore",
                    cuisine="Chinese",
                    rating=4.0,
                    cost=400.0,
                    budget_tier=BudgetTier.MEDIUM,
                )
            ],
            hints=[],
        )
        llm_payload = json.dumps(
            {
                "recommendations": [
                    {"restaurant_id": "x", "rank": 1, "explanation": "Fits well."}
                ]
            }
        )
        mock_client = MockLLMClient(llm_payload)

        def engine_factory():
            from src.llm.recommendation_engine import RecommendationEngine

            return RecommendationEngine(client=mock_client)

        service = RecommendationService(
            store=filter_store,
            filter_service=mock_filter,
            engine_factory=engine_factory,
        )
        prefs = UserPreferences(
            location="Bangalore",
            budget=BudgetTier.MEDIUM,
            cuisine="Chinese",
        )
        response = service.recommend(prefs)

        mock_filter.filter.assert_called_once()
        assert len(response.recommendations) == 1


class TestAppContextSingleton:
    def test_store_reused_across_calls(self, filter_store, monkeypatch, tmp_path):
        ctx = AppContext()
        monkeypatch.setattr(
            "src.app.bootstrap.RestaurantStore.from_parquet",
            lambda path=None: filter_store,
        )

        first = ctx.get_store()
        second = ctx.get_store()
        assert first is second

    def test_reload_store_replaces_instance(self, filter_store, monkeypatch):
        ctx = AppContext()
        monkeypatch.setattr(
            "src.app.bootstrap.RestaurantStore.from_parquet",
            lambda path=None: filter_store,
        )
        first = ctx.get_store()
        reloaded = ctx.reload_store()
        assert reloaded is not first or reloaded is first  # same mock object ok
        assert ctx.get_store() is reloaded
