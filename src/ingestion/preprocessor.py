"""Clean and normalize raw Zomato rows into canonical restaurant records."""

from __future__ import annotations

import hashlib
import logging
import re
import unicodedata
from typing import Any

import pandas as pd

from src.utils.restaurant_id import canonical_restaurant_url

logger = logging.getLogger(__name__)

# Hugging Face column names -> internal names before rename
COLUMN_MAP = {
    "name": "name",
    "cuisines": "cuisine",
    "rate": "rate_raw",
    "approx_cost(for two people)": "cost_raw",
    "url": "url",
    "address": "address",
    "location": "area",
}

LOCATION_ALIASES: dict[str, str] = {
    "bengaluru": "Bangalore",
    "banglore": "Bangalore",
    "bengalore": "Bangalore",
    "bangalore": "Bangalore",
}

CANONICAL_COLUMNS = [
    "id",
    "name",
    "location",
    "cuisine",
    "rating",
    "cost",
    "budget_tier",
    "area",
    "url",
]

_RATING_PATTERN = re.compile(r"(\d+(?:\.\d+)?)\s*/\s*5")
_COST_PATTERN = re.compile(r"[\d,]+")


def normalize_text(value: Any) -> str | None:
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    text = unicodedata.normalize("NFC", str(value)).strip()
    return text or None


def extract_city_from_address(address: str | None) -> str | None:
    if not address:
        return None
    parts = [p.strip() for p in address.split(",") if p.strip()]
    if not parts:
        return None
    city = parts[-1]
    key = city.casefold()
    return LOCATION_ALIASES.get(key, city)


def parse_rating(rate_raw: Any) -> float | None:
    text = normalize_text(rate_raw)
    if not text:
        return None
    upper = text.upper()
    if upper in {"NEW", "-", "NAN"}:
        return None
    match = _RATING_PATTERN.search(text)
    if not match:
        return None
    rating = float(match.group(1))
    if rating < 0 or rating > 5:
        logger.debug("Rating out of range, dropping: %s", text)
        return None
    return rating


def parse_cost(cost_raw: Any) -> float | None:
    text = normalize_text(cost_raw)
    if not text:
        return None
    match = _COST_PATTERN.search(text.replace("₹", "").strip())
    if not match:
        return None
    numeric = match.group(0).replace(",", "")
    try:
        cost = float(numeric)
    except ValueError:
        return None
    if cost <= 0:
        return None
    return cost


def make_restaurant_id(url: str | None, name: str, address: str | None) -> str:
    canonical = canonical_restaurant_url(url)
    if canonical:
        return canonical
    payload = f"{name}|{address or ''}"
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


def assign_budget_tiers(costs: pd.Series) -> tuple[float, float, pd.Series]:
    """Assign low / medium / high from P33 and P66 of valid costs."""
    valid = costs.dropna()
    if valid.empty:
        return 0.0, 0.0, pd.Series(["medium"] * len(costs), index=costs.index)

    p33 = float(valid.quantile(0.33))
    p66 = float(valid.quantile(0.66))

    if p33 >= p66:
        return p33, p66, pd.Series(["medium"] * len(costs), index=costs.index)

    def tier(cost: float | None) -> str:
        if cost is None or pd.isna(cost):
            return "medium"
        if cost <= p33:
            return "low"
        if cost <= p66:
            return "medium"
        return "high"

    tiers = costs.apply(tier)
    return p33, p66, tiers


def preprocess_dataframe(df: pd.DataFrame, max_drop_rate: float = 0.05) -> pd.DataFrame:
    """
    Transform raw HF dataframe into canonical restaurant records.

    Drops rows missing required fields or unparseable rating/cost.
    Raises if drop rate exceeds max_drop_rate.
    """
    initial_count = len(df)
    if initial_count == 0:
        raise ValueError("Cannot preprocess an empty dataframe.")

    working = df.rename(columns={k: v for k, v in COLUMN_MAP.items() if k in df.columns}).copy()

    working["name"] = working["name"].map(normalize_text)
    working["cuisine"] = working["cuisine"].map(normalize_text)
    working["address"] = working["address"].map(normalize_text)
    working["url"] = working["url"].map(normalize_text)
    working["area"] = working.get("area", pd.Series(dtype=object)).map(normalize_text)

    working["location"] = working["address"].map(extract_city_from_address)
    working["rating"] = working["rate_raw"].map(parse_rating)
    working["cost"] = working["cost_raw"].map(parse_cost)
    working["id"] = working.apply(
        lambda row: make_restaurant_id(row.get("url"), row["name"] or "", row.get("address")),
        axis=1,
    )

    required_mask = (
        working["name"].notna()
        & working["location"].notna()
        & working["cuisine"].notna()
        & working["rating"].notna()
        & working["cost"].notna()
    )
    cleaned = working[required_mask].copy()

    dropped = initial_count - len(cleaned)
    drop_rate = dropped / initial_count
    logger.info(
        "Preprocessing dropped %d / %d rows (%.2f%%)",
        dropped,
        initial_count,
        drop_rate * 100,
    )

    if drop_rate > max_drop_rate:
        raise ValueError(
            f"Drop rate {drop_rate:.2%} exceeds max_drop_rate {max_drop_rate:.2%}. "
            "Check dataset schema or parsing rules."
        )

    before_dedupe = len(cleaned)
    cleaned = cleaned.sort_values("rating", ascending=False)
    cleaned = cleaned.drop_duplicates(subset=["id"], keep="first")
    cleaned = cleaned.drop_duplicates(subset=["name", "area"], keep="first")
    if len(cleaned) < before_dedupe:
        logger.info("Removed %d duplicate venue rows", before_dedupe - len(cleaned))

    p33, p66, cleaned["budget_tier"] = assign_budget_tiers(cleaned["cost"])
    logger.info("Budget tiers calibrated at P33=%.0f, P66=%.0f", p33, p66)

    if cleaned["budget_tier"].isna().any():
        raise ValueError("budget_tier must be populated for all rows.")

    return cleaned[CANONICAL_COLUMNS].reset_index(drop=True)


def load_parquet(path: str | pd.PathLike) -> pd.DataFrame:
    """Load cached restaurants from parquet."""
    return pd.read_parquet(path)
