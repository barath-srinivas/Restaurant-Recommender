"""Tests for /api/ready readiness endpoint."""

from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient

from src.api.app import create_app
from src.api.deps import get_cached_recommendation_service
from src.storage.restaurant_store import RestaurantStore


def test_ready_without_parquet() -> None:
    app = create_app()
    with (
        patch("src.config.settings") as mock_settings,
        TestClient(app) as client,
    ):
        mock_settings.parquet_path.exists.return_value = False
        response = client.get("/api/ready")

    assert response.status_code == 200
    data = response.json()
    assert data["data_loaded"] is False
    assert data["status"] == "unavailable"


def test_ready_with_store(filter_store: RestaurantStore) -> None:
    mock_service = MagicMock()
    mock_service.store = filter_store

    app = create_app()
    app.dependency_overrides[get_cached_recommendation_service] = lambda: mock_service

    with (
        patch("src.config.settings") as mock_settings,
        TestClient(app) as client,
    ):
        mock_settings.parquet_path.exists.return_value = True
        response = client.get("/api/ready")

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["data_loaded"] is True
    assert data["restaurant_count"] > 0
