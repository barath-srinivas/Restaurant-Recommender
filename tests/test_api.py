"""Tests for the FastAPI REST layer."""

from __future__ import annotations

from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient

from src.api.app import create_app
from src.api.deps import get_cached_recommendation_service
from src.models import BudgetTier, Recommendation, RecommendationResponse, ResponseMetadata
from src.storage.restaurant_store import RestaurantStore


@pytest.fixture
def api_client(filter_store: RestaurantStore) -> TestClient:
    mock_service = MagicMock()
    mock_service.store = filter_store

    app = create_app()
    app.dependency_overrides[get_cached_recommendation_service] = lambda: mock_service
    return TestClient(app)


def test_health(api_client: TestClient) -> None:
    response = api_client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_metadata(api_client: TestClient, filter_store: RestaurantStore) -> None:
    response = api_client.get("/api/metadata")
    assert response.status_code == 200
    data = response.json()
    assert data["restaurant_count"] == filter_store.count()
    assert data["area_count"] == len(filter_store.get_areas())


def test_areas(api_client: TestClient) -> None:
    response = api_client.get("/api/areas")
    assert response.status_code == 200
    areas = response.json()["areas"]
    assert "Koramangala" in areas or "BTM" in areas


def test_recommend_validation_error(api_client: TestClient) -> None:
    response = api_client.post(
        "/api/recommend",
        json={
            "location": "",
            "budget": "medium",
            "cuisine": "Italian",
            "min_rating": 3.5,
            "top_k": 5,
        },
    )
    assert response.status_code == 422


def test_recommend_success(api_client: TestClient) -> None:
    mock_response = RecommendationResponse(
        recommendations=[
            Recommendation(
                rank=1,
                restaurant_id="https://zomato.com/a",
                name="Alpha",
                cuisine="Italian",
                rating=4.5,
                estimated_cost=300,
                explanation="Great match",
            )
        ],
        summary="Top pick for Italian",
        metadata=ResponseMetadata(
            candidate_count=2,
            filters_applied={"location": "Koramangala", "budget": "medium"},
            model="test-model",
            fallback=False,
        ),
        hints=[],
    )
    service = api_client.app.dependency_overrides[get_cached_recommendation_service]()
    service.recommend.return_value = mock_response

    response = api_client.post(
        "/api/recommend",
        json={
            "location": "Koramangala",
            "budget": BudgetTier.MEDIUM.value,
            "cuisine": "Italian",
            "min_rating": 3.5,
            "top_k": 5,
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data["recommendations"]) == 1
    assert data["recommendations"][0]["name"] == "Alpha"
    assert data["summary"] == "Top pick for Italian"
