"""Deterministic restaurant filtering before LLM ranking."""

from __future__ import annotations

import logging
import unicodedata
from collections import Counter

from src.config import settings
from src.filtering.location import normalize_location, restaurant_matches_location
from src.models.filter_result import FilterResult
from src.models.preferences import UserPreferences
from src.models.restaurant import BudgetTier, Restaurant
from src.storage.restaurant_store import RestaurantStore
from src.utils.restaurant_id import dedupe_restaurants

logger = logging.getLogger(__name__)

_BUDGET_ADJACENT: dict[BudgetTier, BudgetTier] = {
    BudgetTier.LOW: BudgetTier.MEDIUM,
    BudgetTier.MEDIUM: BudgetTier.LOW,
    BudgetTier.HIGH: BudgetTier.MEDIUM,
}


class FilterService:
    def __init__(self, store: RestaurantStore, max_candidates: int | None = None) -> None:
        self._store = store
        self._max_candidates = max_candidates or settings.max_candidates

    def filter(self, preferences: UserPreferences) -> FilterResult:
        """Apply location → rating → cuisine → budget, then cap and sort."""
        candidates = self._store.get_all()
        location = normalize_location(preferences.location)

        candidates = self._apply_location(candidates, location)
        if not candidates:
            return FilterResult(candidates=[], hints=self._hints_empty_location(preferences, location))

        candidates = self._apply_min_rating(candidates, preferences.min_rating)
        if not candidates:
            return FilterResult(
                candidates=[],
                hints=self._hints_empty_rating(preferences, location),
            )

        candidates = self._apply_cuisine(candidates, preferences.cuisine)
        if not candidates:
            return FilterResult(
                candidates=[],
                hints=self._hints_empty_cuisine(preferences, location),
            )

        candidates = self._apply_budget(candidates, preferences.budget)
        if not candidates:
            return FilterResult(
                candidates=[],
                hints=self._hints_empty_budget(preferences, location),
            )

        candidates = dedupe_restaurants(
            sorted(
                candidates,
                key=lambda r: (-r.rating, r.name.casefold(), r.id),
            )
        )
        candidates = self._cap_and_sort(candidates)
        logger.info(
            "Filter produced %d candidates for location=%s cuisine=%s budget=%s",
            len(candidates),
            location,
            preferences.cuisine,
            preferences.budget.value,
        )
        return FilterResult(candidates=candidates, hints=[])

    @staticmethod
    def _apply_location(restaurants: list[Restaurant], location: str) -> list[Restaurant]:
        return [r for r in restaurants if restaurant_matches_location(r, location)]

    @staticmethod
    def _apply_min_rating(restaurants: list[Restaurant], min_rating: float) -> list[Restaurant]:
        return [r for r in restaurants if r.rating >= min_rating]

    @staticmethod
    def _apply_cuisine(restaurants: list[Restaurant], cuisine: str) -> list[Restaurant]:
        needle = _normalize_search_text(cuisine)
        return [r for r in restaurants if needle in _normalize_search_text(r.cuisine)]

    @staticmethod
    def _apply_budget(restaurants: list[Restaurant], budget: BudgetTier) -> list[Restaurant]:
        return [r for r in restaurants if r.budget_tier == budget]

    def _cap_and_sort(self, restaurants: list[Restaurant]) -> list[Restaurant]:
        sorted_rows = sorted(
            restaurants,
            key=lambda r: (-r.rating, r.name.casefold(), r.id),
        )
        return sorted_rows[: self._max_candidates]

    def _hints_empty_location(self, preferences: UserPreferences, location: str) -> list[str]:
        suggestions = self._top_areas(5)
        hint = (
            f"No restaurants found for '{preferences.location}'"
            + (f" (normalized: '{location}')." if location != preferences.location.strip() else ".")
        )
        if suggestions:
            hint += f" Try areas like: {', '.join(suggestions)}."
        hint += " Try relaxing one filter at a time."
        return [hint]

    def _hints_empty_rating(self, preferences: UserPreferences, location: str) -> list[str]:
        return [
            f"No restaurants in {location} rated ≥ {preferences.min_rating}. "
            "Try lowering minimum rating.",
            "Try relaxing one filter at a time.",
        ]

    def _hints_empty_cuisine(self, preferences: UserPreferences, location: str) -> list[str]:
        return [
            f"No '{preferences.cuisine}' restaurants matched in {location}. "
            "Try a broader cuisine (e.g. 'Indian').",
            "Try relaxing one filter at a time.",
        ]

    def _hints_empty_budget(self, preferences: UserPreferences, location: str) -> list[str]:
        adjacent = _BUDGET_ADJACENT[preferences.budget]
        return [
            f"No restaurants in '{preferences.budget.value}' budget range in {location}. "
            f"Try '{adjacent.value}' budget.",
            "Try relaxing one filter at a time.",
        ]

    def _top_areas(self, n: int) -> list[str]:
        counts = Counter(r.area for r in self._store.get_all() if r.area)
        return [area for area, _ in counts.most_common(n)]


def _normalize_search_text(value: str) -> str:
    return unicodedata.normalize("NFC", value).casefold()


def get_candidates(preferences: UserPreferences, store: RestaurantStore | None = None) -> FilterResult:
    """Convenience entry point for filtering."""
    store = store or RestaurantStore.from_parquet()
    return FilterService(store).filter(preferences)
