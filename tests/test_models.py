import pytest
from pydantic import ValidationError

from src.models import BudgetTier, UserPreferences


class TestUserPreferences:
    def test_valid_preferences(self):
        prefs = UserPreferences(
            location="Bangalore",
            budget=BudgetTier.MEDIUM,
            cuisine="Italian",
            min_rating=3.5,
            additional_preferences="family-friendly",
            top_k=5,
        )
        assert prefs.location == "Bangalore"
        assert prefs.budget == BudgetTier.MEDIUM

    def test_strips_whitespace(self):
        prefs = UserPreferences(
            location="  Delhi  ",
            budget="low",
            cuisine=" Chinese ",
        )
        assert prefs.location == "Delhi"
        assert prefs.cuisine == "Chinese"

    def test_rejects_invalid_budget(self):
        with pytest.raises(ValidationError):
            UserPreferences(location="Bangalore", budget="cheap", cuisine="Italian")

    def test_rejects_min_rating_out_of_range(self):
        with pytest.raises(ValidationError):
            UserPreferences(
                location="Bangalore",
                budget=BudgetTier.LOW,
                cuisine="Italian",
                min_rating=10,
            )

    def test_rejects_whitespace_only_location(self):
        with pytest.raises(ValidationError):
            UserPreferences(location="   ", budget=BudgetTier.LOW, cuisine="Italian")

    def test_rejects_top_k_out_of_range(self):
        with pytest.raises(ValidationError):
            UserPreferences(
                location="Bangalore",
                budget=BudgetTier.LOW,
                cuisine="Italian",
                top_k=0,
            )

    def test_empty_additional_preferences_becomes_none(self):
        prefs = UserPreferences(
            location="Bangalore",
            budget=BudgetTier.LOW,
            cuisine="Italian",
            additional_preferences="   ",
        )
        assert prefs.additional_preferences is None

    def test_truncates_long_additional_via_validation(self):
        with pytest.raises(ValidationError):
            UserPreferences(
                location="Bangalore",
                budget=BudgetTier.LOW,
                cuisine="Italian",
                additional_preferences="x" * 501,
            )
