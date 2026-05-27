from pathlib import Path

import pandas as pd
import pytest

from src.ingestion.pipeline import write_parquet_atomic
from src.ingestion.preprocessor import preprocess_dataframe
from src.models import BudgetTier, UserPreferences
from src.storage.restaurant_store import RestaurantStore


@pytest.fixture
def sample_raw_df() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "url": [
                "https://zomato.com/a",
                "https://zomato.com/b",
                "https://zomato.com/c",
                "https://zomato.com/d",
            ],
            "address": [
                "1 Road, Koramangala, Bangalore",
                "2 Street, Bengaluru",
                "3 Ave, Delhi",
                "4 Lane, Mumbai",
            ],
            "name": ["Alpha", "Beta", "Gamma", "Delta"],
            "rate": ["4.5/5", "3.8 /5", "NEW", "2.0/5"],
            "cuisines": [
                "Italian, Pizza",
                "Chinese",
                "North Indian",
                "Cafe",
            ],
            "approx_cost(for two people)": ["300", "1,200", "800", "invalid"],
            "location": ["Koramangala", "BTM", "CP", "Bandra"],
        }
    )


@pytest.fixture
def sample_costs_for_tiers() -> pd.Series:
    return pd.Series([100, 200, 300, 400, 500, 600, 700, 800, 900])


@pytest.fixture
def filter_store(tmp_path: Path, sample_raw_df: pd.DataFrame) -> RestaurantStore:
    df = preprocess_dataframe(sample_raw_df, max_drop_rate=0.5)
    path = tmp_path / "restaurants.parquet"
    write_parquet_atomic(df, path)
    return RestaurantStore.from_parquet(path)


@pytest.fixture
def bangalore_prefs() -> UserPreferences:
    return UserPreferences(
        location="Bangalore",
        budget=BudgetTier.MEDIUM,
        cuisine="North Indian",
        min_rating=3.5,
    )
