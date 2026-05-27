import pytest
from pydantic import ValidationError

from src.models import BudgetTier, UserPreferences
from src.presentation.streamlit_app import (
    build_preferences,
    format_validation_errors,
    resolve_area,
)


class TestStreamlitHelpers:
    def test_resolve_area_from_list(self):
        assert resolve_area("Bangalore", "") == "Bangalore"

    def test_resolve_area_custom(self):
        assert resolve_area("Other (type below)", "  Delhi  ") == "Delhi"

    def test_resolve_area_unselected(self):
        assert resolve_area("— Select an area —", "") == ""

    def test_build_preferences_valid(self):
        prefs = build_preferences(
            location="Bangalore",
            budget=BudgetTier.LOW,
            cuisine="Chinese",
            min_rating=4.0,
            additional_preferences="family-friendly",
            top_k=3,
        )
        assert isinstance(prefs, UserPreferences)
        assert prefs.location == "Bangalore"
        assert prefs.top_k == 3

    def test_build_preferences_rejects_empty_location(self):
        with pytest.raises(ValidationError):
            build_preferences(
                location="",
                budget=BudgetTier.LOW,
                cuisine="Chinese",
                min_rating=0,
                additional_preferences=None,
                top_k=5,
            )

    def test_format_validation_errors(self):
        try:
            UserPreferences(
                location="",
                budget=BudgetTier.LOW,
                cuisine="",
                min_rating=0,
            )
        except ValidationError as exc:
            message = format_validation_errors(exc)
            assert "Location" in message or "location" in message.lower()
            assert "Cuisine" in message or "cuisine" in message.lower()
