"""End-to-end ingestion: load, preprocess, persist parquet."""

from __future__ import annotations

import logging
import os
import tempfile
from pathlib import Path

import pandas as pd

from src.config import settings
from src.ingestion.loader import load_raw_dataset
from src.ingestion.preprocessor import load_parquet, preprocess_dataframe

logger = logging.getLogger(__name__)


def write_parquet_atomic(df: pd.DataFrame, path: Path) -> None:
    """Write parquet via temp file then rename to avoid partial files."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_path = tempfile.mkstemp(suffix=".parquet", dir=path.parent)
    os.close(fd)
    temp = Path(temp_path)
    try:
        df.to_parquet(temp, index=False)
        temp.replace(path)
    except Exception:
        if temp.exists():
            temp.unlink(missing_ok=True)
        raise


def run_ingestion(
    *,
    force: bool = False,
    dataset_id: str | None = None,
    output_path: Path | None = None,
) -> pd.DataFrame:
    """
    Load HF dataset, preprocess, and write parquet cache.

    Returns the processed dataframe.
    """
    output_path = output_path or settings.parquet_path

    if output_path.exists() and not force:
        logger.info("Loading existing cache from %s (use --force to refresh)", output_path)
        return load_parquet(output_path)

    raw = load_raw_dataset(dataset_id=dataset_id)
    processed = preprocess_dataframe(raw, max_drop_rate=settings.max_drop_rate)

    if processed.empty:
        raise ValueError("Preprocessing produced zero rows; parquet not written.")

    write_parquet_atomic(processed, output_path)
    logger.info("Wrote %d restaurants to %s", len(processed), output_path)
    return processed
