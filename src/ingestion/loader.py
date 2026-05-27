"""Load the Zomato dataset from Hugging Face."""

from __future__ import annotations

import logging
from pathlib import Path

import pandas as pd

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

# Single CSV file in the HF dataset repo (avoids `datasets` materializing a full split in RAM).
_HF_CSV_FILENAME = "zomato.csv"


def _validate_raw_columns(df: pd.DataFrame, dataset_id: str) -> pd.DataFrame:
    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(
            f"Dataset schema mismatch for {dataset_id}. Missing columns: {sorted(missing)}. "
            f"Found: {sorted(df.columns)}"
        )
    if df.empty:
        raise ValueError(f"Dataset {dataset_id} returned zero rows.")
    return df


def _load_raw_csv_from_hub(dataset_id: str) -> pd.DataFrame:
    """Download zomato.csv directly — lower memory than datasets.load_dataset()."""
    from huggingface_hub import hf_hub_download

    logger.info("Downloading %s from %s via huggingface_hub", _HF_CSV_FILENAME, dataset_id)
    csv_path = hf_hub_download(
        repo_id=dataset_id,
        filename=_HF_CSV_FILENAME,
        repo_type="dataset",
    )
    df = pd.read_csv(csv_path)
    logger.info("Loaded %d raw rows from CSV", len(df))
    return _validate_raw_columns(df, dataset_id)


def _load_raw_via_datasets(dataset_id: str, split: str) -> pd.DataFrame:
    from datasets import load_dataset

    logger.info("Loading dataset %s (split=%s) via datasets library", dataset_id, split)
    dataset = load_dataset(dataset_id, split=split)
    df = dataset.to_pandas()
    logger.info("Loaded %d raw rows", len(df))
    return _validate_raw_columns(df, dataset_id)


def load_raw_dataset(dataset_id: str | None = None, split: str = "train") -> pd.DataFrame:
    """Download (or load from HF cache) and return the raw dataset as a DataFrame."""
    dataset_id = dataset_id or settings.hf_dataset_id
    logger.info("Loading dataset %s", dataset_id)

    try:
        return _load_raw_csv_from_hub(dataset_id)
    except Exception as exc:
        logger.warning("CSV hub download failed (%s); falling back to datasets loader", exc)
        return _load_raw_via_datasets(dataset_id, split)
