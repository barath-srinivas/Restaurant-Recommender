from src.llm.prompt_builder import PromptBuilder
from src.models import BudgetTier, UserPreferences
from src.models.restaurant import Restaurant


def _restaurant(rid: str, name: str) -> Restaurant:
    return Restaurant(
        id=rid,
        name=name,
        location="Bangalore",
        cuisine="Chinese",
        rating=4.2,
        cost=500.0,
        budget_tier=BudgetTier.MEDIUM,
    )


class TestPromptBuilder:
    def test_includes_all_candidate_ids(self):
        candidates = [_restaurant("id-a", "Alpha"), _restaurant("id-b", "Beta")]
        prefs = UserPreferences(
            location="Bangalore",
            budget=BudgetTier.MEDIUM,
            cuisine="Chinese",
            min_rating=3.5,
            top_k=2,
        )
        messages = PromptBuilder().build_messages(candidates, prefs)
        user = messages[1].content
        assert "id-a" in user
        assert "id-b" in user
        assert "Bangalore" in user
        assert "Chinese" in user
        assert "3.5" in user

    def test_system_prompt_forbids_invented_restaurants(self):
        messages = PromptBuilder().build_messages(
            [_restaurant("id-1", "One")],
            UserPreferences(
                location="Bangalore",
                budget=BudgetTier.LOW,
                cuisine="Italian",
            ),
        )
        assert "Never invent" in messages[0].content or "ONLY" in messages[0].content
