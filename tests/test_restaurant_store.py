from pathlib import Path

import pandas as pd
import pytest

from src.ingestion.pipeline import write_parquet_atomic
from src.ingestion.preprocessor import preprocess_dataframe
from src.models import BudgetTier, Restaurant
from src.storage.restaurant_store import RestaurantStore


@pytest.fixture
def store_parquet(tmp_path: Path, sample_raw_df: pd.DataFrame) -> Path:
    df = preprocess_dataframe(sample_raw_df, max_drop_rate=0.5)
    path = tmp_path / "restaurants.parquet"
    write_parquet_atomic(df, path)
    return path


@pytest.fixture
def restaurant_store(store_parquet: Path) -> RestaurantStore:
    return RestaurantStore.from_parquet(store_parquet)


class TestRestaurantStore:
    def test_load_count(self, restaurant_store: RestaurantStore):
        assert restaurant_store.count() == 2

    def test_get_all(self, restaurant_store: RestaurantStore):
        all_rows = restaurant_store.get_all()
        assert len(all_rows) == 2
        assert all(isinstance(r, Restaurant) for r in all_rows)

    def test_get_by_id_found(self, restaurant_store: RestaurantStore):
        first = restaurant_store.get_all()[0]
        found = restaurant_store.get_by_id(first.id)
        assert found is not None
        assert found.name == first.name
        assert found.budget_tier in BudgetTier

    def test_get_by_id_missing(self, restaurant_store: RestaurantStore):
        assert restaurant_store.get_by_id("nonexistent-id") is None

    def test_spot_check_bangalore(self, restaurant_store: RestaurantStore):
        matches = restaurant_store.filter_by_location("Bangalore")
        assert len(matches) >= 1
        assert all(r.location == "Bangalore" for r in matches)

    def test_metadata_locations(self, restaurant_store: RestaurantStore):
        locations = restaurant_store.get_locations()
        assert "Bangalore" in locations

    def test_metadata_areas(self, restaurant_store: RestaurantStore):
        areas = restaurant_store.get_areas()
        assert "Koramangala" in areas
        assert "BTM" in areas

    def test_cost_thresholds(self, restaurant_store: RestaurantStore):
        thresholds = restaurant_store.get_cost_thresholds()
        assert "p33" in thresholds
        assert "p66" in thresholds
        assert thresholds["p66"] >= thresholds["p33"]

    def test_missing_parquet_raises(self, tmp_path: Path):
        with pytest.raises(FileNotFoundError, match="ingest"):
            RestaurantStore.from_parquet(tmp_path / "missing.parquet")

    def test_empty_dataframe_raises(self):
        empty = pd.DataFrame(
            columns=["id", "name", "location", "cuisine", "rating", "cost", "budget_tier"]
        )
        with pytest.raises(ValueError, match="empty"):
            RestaurantStore.from_dataframe(empty)
