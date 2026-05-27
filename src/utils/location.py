"""Location normalization and area matching (shared by store and filter)."""

from __future__ import annotations

from src.models.restaurant import Restaurant

LOCATION_ALIASES: dict[str, str] = {
    "bengaluru": "Bangalore",
    "banglore": "Bangalore",
    "bengalore": "Bangalore",
    "bangalore": "Bangalore",
}


def normalize_location(location: str) -> str:
    """Normalize user location input to canonical city name when possible."""
    text = location.strip()
    if not text:
        return text
    return LOCATION_ALIASES.get(text.casefold(), text)


def restaurant_matches_location(restaurant: Restaurant, query: str) -> bool:
    """
    Match user location against neighborhood (area) or city.

    - Exact area match: "Bellandur", "Domlur", "HSR"
    - Exact city match: "Bangalore"
    - Substring on area for partial names: "Koramangala" → all Koramangala blocks
    """
    normalized = normalize_location(query)
    needle = normalized.casefold()
    area = (restaurant.area or "").casefold()
    city = restaurant.location.casefold()

    if area == needle or city == needle:
        return True
    if area and len(needle) >= 3 and needle in area:
        return True
    return False
