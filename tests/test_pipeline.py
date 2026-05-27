from pathlib import Path

import pandas as pd
import pytest

from src.ingestion.pipeline import run_ingestion, write_parquet_atomic
from src.ingestion.preprocessor import preprocess_dataframe


def test_write_parquet_atomic_roundtrip(tmp_path: Path, sample_raw_df: pd.DataFrame):
    df = preprocess_dataframe(sample_raw_df, max_drop_rate=0.5)
    path = tmp_path / "restaurants.parquet"
    write_parquet_atomic(df, path)
    loaded = pd.read_parquet(path)
    assert len(loaded) == len(df)
    assert list(loaded.columns) == list(df.columns)


def test_run_ingestion_uses_cache(tmp_path: Path, sample_raw_df: pd.DataFrame, monkeypatch):
    processed = preprocess_dataframe(sample_raw_df, max_drop_rate=0.5)
    cache = tmp_path / "restaurants.parquet"
    write_parquet_atomic(processed, cache)

    def fail_load(*_args, **_kwargs):
        raise AssertionError("Should not download when cache exists")

    monkeypatch.setattr("src.ingestion.pipeline.load_raw_dataset", fail_load)
    result = run_ingestion(force=False, output_path=cache)
    assert len(result) == len(processed)
