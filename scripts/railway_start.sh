#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."
export PYTHONPATH="${PYTHONPATH:-.}"

PARQUET="${DATA_CACHE_DIR:-data}/${RESTAURANTS_PARQUET:-restaurants.parquet}"

if [ ! -f "$PARQUET" ]; then
  echo "==> Parquet not found at $PARQUET — running ingestion (may take several minutes)..."
  python -m src.main ingest --force
  echo "==> Ingestion finished."
else
  echo "==> Using existing parquet at $PARQUET"
fi

exec uvicorn src.api.app:app --host 0.0.0.0 --port "${PORT:-8000}"
