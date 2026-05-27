"""Application bootstrap: shared store and service wiring."""

from __future__ import annotations

import logging

from src.config import settings
from src.ingestion.pipeline import run_ingestion
from src.storage.restaurant_store import RestaurantStore

logger = logging.getLogger(__name__)


class AppContext:
    """Holds process-wide singletons (restaurant store)."""

    def __init__(self) -> None:
        self._store: RestaurantStore | None = None

    def get_store(self, *, auto_ingest: bool = False) -> RestaurantStore:
        """Return cached store; optionally run ingest if parquet is missing."""
        if self._store is not None:
            return self._store

        if not settings.parquet_path.exists():
            if auto_ingest:
                logger.info("Parquet cache missing; running ingestion")
                run_ingestion()
            else:
                raise FileNotFoundError(
                    f"Restaurant cache not found at {settings.parquet_path}. "
                    "Run `python -m src.main ingest` first."
                )

        self._store = RestaurantStore.from_parquet()
        return self._store

    def reload_store(self) -> RestaurantStore:
        """Reload store from disk (e.g. after ingest)."""
        self._store = RestaurantStore.from_parquet()
        logger.info("Restaurant store reloaded (%d rows)", self._store.count())
        return self._store

    def clear_store(self) -> None:
        self._store = None


_context: AppContext | None = None


def get_app_context() -> AppContext:
    global _context
    if _context is None:
        _context = AppContext()
    return _context
