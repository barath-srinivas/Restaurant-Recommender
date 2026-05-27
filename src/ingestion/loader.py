"""Load the Zomato dataset from Hugging Face."""

from __future__ import annotations

import logging

import pandas as pd
from datasets import load_dataset

from src.config import settings

logger = logging.getLogger(__name__)

REQUIRED_COLUMNS = frozenset(
    {
        "url",
        "address",
        "name",
        "rate",
        "cuisines",
        "approx_cost(for two people)",
    }
)


def load_raw_dataset(dataset_id: str | None = None, split: str = "train") -> pd.DataFrame:
    """Download (or load from HF cache) and return the raw dataset as a DataFrame."""
    dataset_id = dataset_id or settings.hf_dataset_id
    logger.info("Loading dataset %s (split=%s)", dataset_id, split)

    dataset = load_dataset(dataset_id, split=split)
    df = dataset.to_pandas()

    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(
            f"Dataset schema mismatch for {dataset_id}. Missing columns: {sorted(missing)}. "
            f"Found: {sorted(df.columns)}"
        )

    if df.empty:
        raise ValueError(f"Dataset {dataset_id} returned zero rows.")

    logger.info("Loaded %d raw rows", len(df))
    return df
