#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."
export PYTHONPATH="${PYTHONPATH:-.}"

DATA_DIR="${DATA_CACHE_DIR:-data}"
PARQUET_NAME="${RESTAURANTS_PARQUET:-restaurants.parquet}"
PARQUET="${DATA_DIR}/${PARQUET_NAME}"
BUNDLED="deploy/restaurants.parquet"

mkdir -p "$DATA_DIR"

if [ ! -f "$PARQUET" ]; then
  if [ -f "$BUNDLED" ]; then
    echo "==> Using bundled parquet from $BUNDLED"
    cp "$BUNDLED" "$PARQUET"
  else
    echo "==> Parquet not found — running ingest (needs ~1–2 GB RAM; hobby plans may OOM)"
    if ! python -m src.main ingest --force; then
      echo "ERROR: Ingest failed. Use a larger Railway plan, set HF_TOKEN, or commit deploy/restaurants.parquet."
      exit 1
    fi
  fi
else
  echo "==> Using existing parquet at $PARQUET"
fi

exec uvicorn src.api.app:app --host 0.0.0.0 --port "${PORT:-8000}"
