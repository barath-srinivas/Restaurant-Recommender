"""FastAPI application factory."""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from src.api.deps import get_cached_recommendation_service
from src.api.routes import router
from src.app.bootstrap import get_app_context
from src.config import settings
from src.ingestion.pipeline import run_ingestion

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Load restaurant data on startup; optionally ingest if parquet is missing."""
    parquet = settings.parquet_path
    if not parquet.exists():
        if settings.auto_ingest_if_missing:
            logger.warning(
                "Parquet missing at %s; running ingestion (first deploy may take several minutes)",
                parquet,
            )
            try:
                run_ingestion(force=True)
                get_cached_recommendation_service.cache_clear()
                store = get_app_context().reload_store()
                if not parquet.exists() or store.count() == 0:
                    raise RuntimeError("Ingestion finished but restaurant store is empty")
                logger.info("Startup ingestion complete: %d restaurants", store.count())
            except Exception:
                logger.exception("Startup ingestion failed")
                raise
        else:
            logger.warning(
                "Parquet missing at %s. Set AUTO_INGEST_IF_MISSING=true or run ingest manually.",
                parquet,
            )
    else:
        try:
            store = get_app_context().get_store()
            logger.info("Restaurant store ready: %d restaurants", store.count())
        except Exception:
            logger.exception("Failed to load restaurant store at startup")
    yield


def create_app() -> FastAPI:
    app = FastAPI(
        title="TasteFinder API",
        description="AI-powered restaurant recommendations from Zomato data",
        version="1.0.0",
        lifespan=lifespan,
    )
    cors_kwargs: dict[str, object] = {
        "allow_credentials": True,
        "allow_methods": ["*"],
        "allow_headers": ["*"],
    }
    if settings.cors_origin_list:
        cors_kwargs["allow_origins"] = settings.cors_origin_list
    if settings.cors_origin_regex_pattern:
        cors_kwargs["allow_origin_regex"] = settings.cors_origin_regex_pattern
    app.add_middleware(CORSMiddleware, **cors_kwargs)

    @app.exception_handler(FileNotFoundError)
    async def parquet_missing_handler(_request: Request, _exc: FileNotFoundError) -> JSONResponse:
        return _data_unavailable_response()

    @app.exception_handler(ValueError)
    async def store_value_error_handler(_request: Request, exc: ValueError) -> JSONResponse:
        if "restaurant store" in str(exc).casefold() or "ingest" in str(exc).casefold():
            return _data_unavailable_response()
        return JSONResponse(status_code=500, content={"detail": str(exc)})

    app.include_router(router)
    return app


def _data_unavailable_response() -> JSONResponse:
    return JSONResponse(
        status_code=503,
        content={
            "detail": (
                "Restaurant data not loaded. On Railway: set AUTO_INGEST_IF_MISSING=true "
                "and redeploy, or run `python -m src.main ingest --force` in the shell."
            ),
        },
    )


app = create_app()
