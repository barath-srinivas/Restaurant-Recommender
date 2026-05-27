"""Rank and explain restaurants using Groq."""

from __future__ import annotations

import logging

from src.config import settings
from src.llm.client import LLMClient, build_groq_client
from src.llm.prompt_builder import PromptBuilder
from src.llm.response_parser import ResponseParser
from src.models.preferences import UserPreferences
from src.models.recommendation import (
    Recommendation,
    RecommendationResponse,
    ResponseMetadata,
)
from src.models.restaurant import Restaurant
from src.utils.restaurant_id import canonical_restaurant_url, dedupe_restaurants
from src.utils.restaurant_images import pick_restaurant_image

logger = logging.getLogger(__name__)


class RecommendationEngine:
    def __init__(
        self,
        client: LLMClient | None = None,
        prompt_builder: PromptBuilder | None = None,
        parser: ResponseParser | None = None,
    ) -> None:
        self._client = client or build_groq_client()
        self._prompt_builder = prompt_builder or PromptBuilder()
        self._parser = parser or ResponseParser()

    @property
    def model_name(self) -> str:
        if hasattr(self._client, "model_name"):
            return str(self._client.model_name)
        return settings.groq_model

    def rank_and_explain(
        self,
        candidates: list[Restaurant],
        preferences: UserPreferences,
    ) -> RecommendationResponse:
        if not candidates:
            raise ValueError("rank_and_explain requires at least one candidate")

        candidates = dedupe_restaurants(
            sorted(
                candidates,
                key=lambda r: (-r.rating, r.name.casefold(), r.id),
            )
        )
        allowed_ids = {r.id for r in candidates}
        by_id = {r.id: r for r in candidates}
        filters_applied = {
            "location": preferences.location,
            "budget": preferences.budget.value,
            "cuisine": preferences.cuisine,
            "min_rating": preferences.min_rating,
        }

        try:
            messages = self._prompt_builder.build_messages(candidates, preferences)
            raw = self._client.complete(messages)
            parsed = self._parser.parse(raw, allowed_ids, preferences.top_k)
            recommendations = self._to_recommendations(parsed.recommendations, by_id)
            return RecommendationResponse(
                recommendations=recommendations,
                summary=parsed.summary,
                metadata=ResponseMetadata(
                    candidate_count=len(candidates),
                    filters_applied=filters_applied,
                    model=self.model_name,
                    fallback=False,
                ),
            )
        except Exception as exc:
            logger.warning("LLM ranking failed, using fallback: %s", exc)
            return self._fallback_response(
                candidates=candidates,
                preferences=preferences,
                filters_applied=filters_applied,
            )

    def summarize(self, recommendations: list[Recommendation]) -> str | None:
        if not recommendations:
            return None
        names = ", ".join(r.name for r in recommendations[:3])
        return f"Top picks include {names} based on your preferences."

    @staticmethod
    def _to_recommendations(
        parsed_items: list,
        by_id: dict[str, Restaurant],
    ) -> list[Recommendation]:
        results: list[Recommendation] = []
        for item in parsed_items:
            restaurant = by_id[item.restaurant_id]
            results.append(
                Recommendation(
                    rank=item.rank,
                    restaurant_id=restaurant.id,
                    name=restaurant.name,
                    cuisine=restaurant.cuisine,
                    rating=restaurant.rating,
                    estimated_cost=restaurant.cost,
                    explanation=item.explanation,
                    image_url=pick_restaurant_image(restaurant.id, restaurant.cuisine),
                )
            )
        return dedupe_recommendations(results)

    def _fallback_response(
        self,
        candidates: list[Restaurant],
        preferences: UserPreferences,
        filters_applied: dict,
    ) -> RecommendationResponse:
        sorted_candidates = sorted(
            candidates,
            key=lambda r: (-r.rating, r.name.casefold()),
        )[: preferences.top_k]
        recommendations = dedupe_recommendations(
            [
                Recommendation(
                    rank=index,
                    restaurant_id=r.id,
                    name=r.name,
                    cuisine=r.cuisine,
                    rating=r.rating,
                    estimated_cost=r.cost,
                    explanation=(
                        f"Rated {r.rating}/5 with estimated cost ₹{r.cost:.0f} for two. "
                        f"Matches your preference for {preferences.location} and "
                        f"{preferences.cuisine}. (AI ranking temporarily unavailable.)"
                    ),
                    image_url=pick_restaurant_image(r.id, r.cuisine),
                )
                for index, r in enumerate(sorted_candidates, start=1)
            ]
        )
        return RecommendationResponse(
            recommendations=recommendations,
            summary="Showing top picks by rating (AI ranking temporarily unavailable).",
            metadata=ResponseMetadata(
                candidate_count=len(candidates),
                filters_applied=filters_applied,
                model=self.model_name,
                fallback=True,
            ),
        )


def dedupe_recommendations(recommendations: list[Recommendation]) -> list[Recommendation]:
    """Drop duplicate venues from final output (same canonical URL or name)."""
    seen: set[tuple[str, str]] = set()
    unique: list[Recommendation] = []
    for rec in recommendations:
        url_key = canonical_restaurant_url(rec.restaurant_id)
        dedupe_key = (url_key or rec.restaurant_id, rec.name.casefold())
        if dedupe_key in seen:
            continue
        seen.add(dedupe_key)
        unique.append(rec)
    return [
        rec.model_copy(update={"rank": index})
        for index, rec in enumerate(unique, start=1)
    ]
