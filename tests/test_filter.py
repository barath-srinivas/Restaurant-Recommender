import time
from pathlib import Path

import pandas as pd
import pytest

from src.config import settings
from src.filtering.filter_service import FilterService, get_candidates
from src.ingestion.pipeline import write_parquet_atomic
from src.ingestion.preprocessor import preprocess_dataframe
from src.models import BudgetTier, UserPreferences
from src.storage.restaurant_store import RestaurantStore


@pytest.fixture
def filter_store(tmp_path: Path, sample_raw_df: pd.DataFrame) -> RestaurantStore:
    df = preprocess_dataframe(sample_raw_df, max_drop_rate=0.5)
    path = tmp_path / "restaurants.parquet"
    write_parquet_atomic(df, path)
    return RestaurantStore.from_parquet(path)


@pytest.fixture
def filter_service(filter_store: RestaurantStore) -> FilterService:
    return FilterService(filter_store, max_candidates=10)


class TestFilterDimensions:
    def test_location_case_insensitive(self, filter_service: FilterService):
        prefs = UserPreferences(
            location="bangalore",
            budget=BudgetTier.LOW,
            cuisine="Italian",
            min_rating=0,
        )
        result = filter_service.filter(prefs)
        assert len(result.candidates) == 1
        assert result.candidates[0].name == "Alpha"

    def test_area_exact_match(self, filter_service: FilterService):
        prefs = UserPreferences(
            location="Koramangala",
            budget=BudgetTier.LOW,
            cuisine="Italian",
            min_rating=0,
        )
        result = filter_service.filter(prefs)
        assert len(result.candidates) == 1
        assert result.candidates[0].area == "Koramangala"

    def test_area_btm_match(self, filter_service: FilterService):
        prefs = UserPreferences(
            location="BTM",
            budget=BudgetTier.HIGH,
            cuisine="Chinese",
            min_rating=0,
        )
        result = filter_service.filter(prefs)
        assert len(result.candidates) == 1
        assert result.candidates[0].name == "Beta"

    def test_location_alias_bengaluru(self, filter_service: FilterService):
        prefs = UserPreferences(
            location="Bengaluru",
            budget=BudgetTier.HIGH,
            cuisine="Chinese",
            min_rating=0,
        )
        result = filter_service.filter(prefs)
        assert len(result.candidates) == 1
        assert result.candidates[0].name == "Beta"

    def test_cuisine_substring_multi_value(self, filter_service: FilterService):
        prefs = UserPreferences(
            location="Bangalore",
            budget=BudgetTier.LOW,
            cuisine="Pizza",
            min_rating=0,
        )
        result = filter_service.filter(prefs)
        assert len(result.candidates) == 1
        assert "Pizza" in result.candidates[0].cuisine

    def test_min_rating_filters(self, filter_service: FilterService):
        prefs = UserPreferences(
            location="Bangalore",
            budget=BudgetTier.HIGH,
            cuisine="Chinese",
            min_rating=4.0,
        )
        result = filter_service.filter(prefs)
        assert result.is_empty

    def test_budget_tier(self, filter_service: FilterService):
        prefs = UserPreferences(
            location="Bangalore",
            budget=BudgetTier.LOW,
            cuisine="Italian",
            min_rating=4.0,
        )
        result = filter_service.filter(prefs)
        assert len(result.candidates) == 1
        assert result.candidates[0].budget_tier == BudgetTier.LOW


class TestCombinedFilters:
    def test_bangalore_chinese_low_min_rating(self, filter_store: RestaurantStore):
        """Chinese in Bangalore exists but not in low budget tier."""
        prefs = UserPreferences(
            location="Bangalore",
            budget=BudgetTier.LOW,
            cuisine="Chinese",
            min_rating=3.5,
        )
        result = get_candidates(prefs, store=filter_store)
        assert result.is_empty
        assert any("budget" in h.lower() for h in result.hints)

    def test_bangalore_chinese_high_min_rating(self, filter_store: RestaurantStore):
        prefs = UserPreferences(
            location="Bangalore",
            budget=BudgetTier.HIGH,
            cuisine="Chinese",
            min_rating=3.5,
        )
        result = get_candidates(prefs, store=filter_store)
        assert len(result.candidates) == 1
        assert result.candidates[0].name == "Beta"
        assert result.candidates[0].rating >= 3.5

    def test_impossible_location(self, filter_service: FilterService):
        prefs = UserPreferences(
            location="XYZ",
            budget=BudgetTier.MEDIUM,
            cuisine="Italian",
            min_rating=0,
        )
        result = filter_service.filter(prefs)
        assert result.is_empty
        assert len(result.hints) >= 1
        assert "XYZ" in result.hints[0]

    def test_impossible_cuisine(self, filter_service: FilterService):
        prefs = UserPreferences(
            location="Bangalore",
            budget=BudgetTier.LOW,
            cuisine="Ethiopian",
            min_rating=0,
        )
        result = filter_service.filter(prefs)
        assert result.is_empty
        assert any("Ethiopian" in h for h in result.hints)


class TestCapAndSort:
    def test_respects_max_candidates(self, tmp_path: Path):
        rows = []
        for i in range(40):
            rows.append(
                {
                    "id": f"id-{i}",
                    "name": f"Rest {i:02d}",
                    "location": "Bangalore",
                    "cuisine": "Chinese",
                    "rating": 3.0 + (i % 10) * 0.1,
                    "cost": 300.0,
                    "budget_tier": "low",
                    "area": "Area",
                    "url": f"https://example.com/{i}",
                }
            )
        df = pd.DataFrame(rows)
        path = tmp_path / "many.parquet"
        write_parquet_atomic(df, path)
        store = RestaurantStore.from_parquet(path)
        service = FilterService(store, max_candidates=15)

        prefs = UserPreferences(
            location="Bangalore",
            budget=BudgetTier.LOW,
            cuisine="Chinese",
            min_rating=0,
        )
        result = service.filter(prefs)
        assert len(result.candidates) == 15
        ratings = [r.rating for r in result.candidates]
        assert ratings == sorted(ratings, reverse=True)

    def test_tiebreaker_sorts_by_name(self, tmp_path: Path):
        df = pd.DataFrame(
            [
                {
                    "id": "b",
                    "name": "Bravo",
                    "location": "Bangalore",
                    "cuisine": "Chinese",
                    "rating": 4.0,
                    "cost": 300.0,
                    "budget_tier": "low",
                    "area": None,
                    "url": None,
                },
                {
                    "id": "a",
                    "name": "Alpha",
                    "location": "Bangalore",
                    "cuisine": "Chinese",
                    "rating": 4.0,
                    "cost": 300.0,
                    "budget_tier": "low",
                    "area": None,
                    "url": None,
                },
            ]
        )
        path = tmp_path / "tie.parquet"
        write_parquet_atomic(df, path)
        store = RestaurantStore.from_parquet(path)
        result = FilterService(store).filter(
            UserPreferences(
                location="Bangalore",
                budget=BudgetTier.LOW,
                cuisine="Chinese",
                min_rating=0,
            )
        )
        assert [r.name for r in result.candidates] == ["Alpha", "Bravo"]


class TestPerformance:
    @pytest.mark.skipif(
        not settings.parquet_path.exists(),
        reason="Full parquet cache required",
    )
    def test_filter_under_100ms_on_full_store(self):
        store = RestaurantStore.from_parquet()
        service = FilterService(store)
        prefs = UserPreferences(
            location="Bangalore",
            budget=BudgetTier.MEDIUM,
            cuisine="Indian",
            min_rating=3.5,
        )
        start = time.perf_counter()
        result = service.filter(prefs)
        elapsed_ms = (time.perf_counter() - start) * 1000
        assert elapsed_ms < 100, f"Filter took {elapsed_ms:.1f}ms"
        assert len(result.candidates) <= settings.max_candidates
