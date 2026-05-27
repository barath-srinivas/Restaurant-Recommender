"""Read-only in-memory restaurant store backed by parquet cache."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from src.config import settings
from src.models.restaurant import Restaurant
from src.utils.location import restaurant_matches_location

logger = logging.getLogger(__name__)

REQUIRED_PARQUET_COLUMNS = frozenset(
    {"id", "name", "location", "cuisine", "rating", "cost", "budget_tier"}
)


@dataclass(frozen=True)
class StoreMetadata:
    """Derived metadata for filtering and UI."""

    locations: tuple[str, ...]
    areas: tuple[str, ...]
    cost_p33: float
    cost_p66: float
    row_count: int


class RestaurantStore:
    def __init__(self, restaurants: list[Restaurant], metadata: StoreMetadata) -> None:
        if not restaurants:
            raise ValueError(
                "Restaurant store cannot be empty. Run `python -m src.main ingest` first."
            )
        self._restaurants = restaurants
        self._by_id = {r.id: r for r in restaurants}
        self.metadata = metadata

    @classmethod
    def from_parquet(cls, path: Path | None = None) -> RestaurantStore:
        path = path or settings.parquet_path
        if not path.exists():
            raise FileNotFoundError(
                f"Restaurant cache not found at {path}. Run `python -m src.main ingest` first."
            )
        logger.info("Loading restaurant store from %s", path)
        df = pd.read_parquet(path)
        return cls.from_dataframe(df)

    @classmethod
    def from_dataframe(cls, df: pd.DataFrame) -> RestaurantStore:
        if df.empty:
            raise ValueError(
                "Restaurant store cannot be empty. Run `python -m src.main ingest` first."
            )

        missing = REQUIRED_PARQUET_COLUMNS - set(df.columns)
        if missing:
            raise ValueError(f"Parquet missing required columns: {sorted(missing)}")

        restaurants: list[Restaurant] = []
        for record in df.to_dict(orient="records"):
            restaurants.append(Restaurant.model_validate(record))

        costs = df["cost"].dropna()
        if costs.empty:
            raise ValueError("Cannot build store metadata: no valid cost values.")

        p33 = float(costs.quantile(0.33))
        p66 = float(costs.quantile(0.66))
        if p33 >= p66:
            p66 = p33

        locations = tuple(sorted(df["location"].dropna().astype(str).unique()))
        areas = tuple(sorted(df["area"].dropna().astype(str).unique()))

        metadata = StoreMetadata(
            locations=locations,
            areas=areas,
            cost_p33=p33,
            cost_p66=p66,
            row_count=len(restaurants),
        )
        logger.info(
            "Store ready: %d restaurants, %d areas, %d cities, P33=%.0f, P66=%.0f",
            metadata.row_count,
            len(metadata.areas),
            len(metadata.locations),
            metadata.cost_p33,
            metadata.cost_p66,
        )
        return cls(restaurants, metadata)

    def get_all(self) -> list[Restaurant]:
        return list(self._restaurants)

    def get_by_id(self, restaurant_id: str) -> Restaurant | None:
        return self._by_id.get(restaurant_id)

    def count(self) -> int:
        return len(self._restaurants)

    def get_locations(self) -> list[str]:
        return list(self.metadata.locations)

    def get_areas(self) -> list[str]:
        """Neighborhood/area names for UI dropdowns and area-level filtering."""
        return list(self.metadata.areas)

    def get_cost_thresholds(self) -> dict[str, float]:
        return {"p33": self.metadata.cost_p33, "p66": self.metadata.cost_p66}

    def filter_by_location(self, location: str) -> list[Restaurant]:
        return [r for r in self._restaurants if restaurant_matches_location(r, location)]
