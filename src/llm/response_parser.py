"""Parse Groq JSON responses into ranked recommendations."""

from __future__ import annotations

import json
import logging
import re
from dataclasses import dataclass

from src.utils.restaurant_id import canonical_restaurant_url

logger = logging.getLogger(__name__)

_JSON_FENCE_PATTERN = re.compile(r"```(?:json)?\s*([\s\S]*?)\s*```", re.IGNORECASE)


@dataclass(frozen=True)
class ParsedRecommendation:
    restaurant_id: str
    rank: int
    explanation: str


@dataclass(frozen=True)
class ParseResult:
    recommendations: list[ParsedRecommendation]
    summary: str | None


class ResponseParser:
    def parse(self, text: str, allowed_ids: set[str], top_k: int) -> ParseResult:
        payload = self._load_json(text)
        raw_items = payload.get("recommendations")
        if not isinstance(raw_items, list):
            raise ValueError("Missing or invalid 'recommendations' array in LLM response")

        id_lookup = self._build_id_lookup(allowed_ids)
        seen: set[str] = set()
        parsed: list[ParsedRecommendation] = []

        for item in raw_items:
            if not isinstance(item, dict):
                continue
            restaurant_id = self._resolve_restaurant_id(
                str(item.get("restaurant_id", "")).strip(),
                id_lookup,
            )
            if not restaurant_id:
                logger.warning(
                    "Dropping invalid restaurant_id from LLM: %s",
                    item.get("restaurant_id"),
                )
                continue
            if restaurant_id in seen:
                continue
            seen.add(restaurant_id)

            try:
                rank = int(item.get("rank", len(parsed) + 1))
            except (TypeError, ValueError):
                rank = len(parsed) + 1

            explanation = str(item.get("explanation", "")).strip()
            if not explanation:
                explanation = "Recommended based on your preferences."

            parsed.append(
                ParsedRecommendation(
                    restaurant_id=restaurant_id,
                    rank=rank,
                    explanation=explanation,
                )
            )

        if not parsed:
            raise ValueError("No valid recommendations after parsing LLM response")

        parsed.sort(key=lambda r: r.rank)
        summary = payload.get("summary")
        summary_str = str(summary).strip() if summary else None

        return ParseResult(
            recommendations=parsed[:top_k],
            summary=summary_str,
        )

    @staticmethod
    def _build_id_lookup(allowed_ids: set[str]) -> dict[str, str]:
        """Map exact and canonical URL ids back to stored candidate ids."""
        lookup: dict[str, str] = {}
        for restaurant_id in allowed_ids:
            lookup[restaurant_id] = restaurant_id
            canonical = canonical_restaurant_url(restaurant_id)
            if canonical:
                lookup.setdefault(canonical, restaurant_id)
                lookup.setdefault(canonical.rstrip("/"), restaurant_id)
        return lookup

    @staticmethod
    def _resolve_restaurant_id(raw_id: str, lookup: dict[str, str]) -> str | None:
        if not raw_id:
            return None
        if raw_id in lookup:
            return lookup[raw_id]
        canonical = canonical_restaurant_url(raw_id)
        if canonical and canonical in lookup:
            return lookup[canonical]
        return None

    @staticmethod
    def _load_json(text: str) -> dict:
        cleaned = text.strip()
        fence = _JSON_FENCE_PATTERN.search(cleaned)
        if fence:
            cleaned = fence.group(1).strip()

        try:
            data = json.loads(cleaned)
        except json.JSONDecodeError as exc:
            raise ValueError(f"LLM response is not valid JSON: {exc}") from exc

        if not isinstance(data, dict):
            raise ValueError("LLM JSON root must be an object")
        return data
