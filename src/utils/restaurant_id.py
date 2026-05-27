"""Stable keys for collapsing duplicate venue rows."""

from __future__ import annotations

from src.models.restaurant import Restaurant


def canonical_restaurant_url(url: str | None) -> str | None:
    """Strip tracking/query params so the same venue shares one id."""
    if not url:
        return None
    base = url.split("?", 1)[0].strip().rstrip("/")
    return base or None


def restaurant_dedupe_key(restaurant: Restaurant) -> tuple[str, str]:
    """Stable key for collapsing duplicate venue rows."""
    area = (restaurant.area or "").casefold()
    return (restaurant.name.casefold(), area)


def dedupe_restaurants(restaurants: list[Restaurant]) -> list[Restaurant]:
    """Keep the first (highest-rated) row per venue when list is pre-sorted."""
    seen_urls: set[str] = set()
    seen_names: set[tuple[str, str]] = set()
    result: list[Restaurant] = []
    for restaurant in restaurants:
        url_key = canonical_restaurant_url(restaurant.id)
        name_area_key = restaurant_dedupe_key(restaurant)
        if url_key and url_key in seen_urls:
            continue
        if name_area_key in seen_names:
            continue
        if url_key:
            seen_urls.add(url_key)
        seen_names.add(name_area_key)
        result.append(restaurant)
    return result
