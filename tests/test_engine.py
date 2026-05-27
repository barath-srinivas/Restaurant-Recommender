import json

import pytest

from src.llm.client import ChatMessage, LLMClient
from src.llm.recommendation_engine import RecommendationEngine
from src.models import BudgetTier, UserPreferences
from src.models.restaurant import Restaurant


class MockLLMClient(LLMClient):
    def __init__(self, response: str, model_name: str = "mock-groq") -> None:
        self._response = response
        self.model_name = model_name
        self.messages: list[ChatMessage] = []

    def complete(self, messages: list[ChatMessage]) -> str:
        self.messages = messages
        return self._response


def _candidates() -> list[Restaurant]:
    return [
        Restaurant(
            id="id-a",
            name="Alpha",
            location="Bangalore",
            cuisine="Chinese",
            rating=4.5,
            cost=300.0,
            budget_tier=BudgetTier.LOW,
        ),
        Restaurant(
            id="id-b",
            name="Beta",
            location="Bangalore",
            cuisine="Chinese",
            rating=4.0,
            cost=800.0,
            budget_tier=BudgetTier.HIGH,
        ),
    ]


class TestRecommendationEngine:
    def test_mocked_llm_end_to_end(self):
        payload = {
            "recommendations": [
                {
                    "restaurant_id": "id-a",
                    "rank": 1,
                    "explanation": "Top-rated Chinese spot in your budget.",
                }
            ],
            "summary": "Alpha is the best match.",
        }
        client = MockLLMClient(json.dumps(payload))
        engine = RecommendationEngine(client=client)
        prefs = UserPreferences(
            location="Bangalore",
            budget=BudgetTier.LOW,
            cuisine="Chinese",
            min_rating=4.0,
            top_k=1,
        )
        response = engine.rank_and_explain(_candidates(), prefs)

        assert len(response.recommendations) == 1
        rec = response.recommendations[0]
        assert rec.restaurant_id == "id-a"
        assert rec.name == "Alpha"
        assert rec.rating == 4.5
        assert rec.estimated_cost == 300.0
        assert "Chinese" in rec.explanation
        assert response.metadata.fallback is False
        assert response.metadata.candidate_count == 2
        assert response.summary == "Alpha is the best match."

    def test_fallback_on_llm_failure(self):
        class FailingClient(LLMClient):
            def complete(self, messages: list[ChatMessage]) -> str:
                raise RuntimeError("Groq unavailable")

        engine = RecommendationEngine(client=FailingClient())
        prefs = UserPreferences(
            location="Bangalore",
            budget=BudgetTier.LOW,
            cuisine="Chinese",
            top_k=2,
        )
        response = engine.rank_and_explain(_candidates(), prefs)

        assert len(response.recommendations) == 2
        assert response.recommendations[0].name == "Alpha"
        assert response.metadata.fallback is True
        assert "unavailable" in response.recommendations[0].explanation.lower()

    def test_empty_candidates_raises(self):
        engine = RecommendationEngine(client=MockLLMClient("{}"))
        prefs = UserPreferences(
            location="Bangalore",
            budget=BudgetTier.LOW,
            cuisine="Chinese",
        )
        with pytest.raises(ValueError, match="at least one"):
            engine.rank_and_explain([], prefs)
