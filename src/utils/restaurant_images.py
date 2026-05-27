"""Curated food/restaurant imagery — the HF dataset has no photo URLs."""

from __future__ import annotations

import hashlib
import re

# Stable Unsplash CDN URLs (w=800 h=450 crop). Used as deterministic placeholders.
_DEFAULT_POOL = [
    "https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?w=800&h=450&fit=crop",
    "https://images.unsplash.com/photo-1414235077428-338989a2e8c0?w=800&h=450&fit=crop",
    "https://images.unsplash.com/photo-1559339352-11d035aa65de?w=800&h=450&fit=crop",
    "https://images.unsplash.com/photo-1552566626-52f8b828add9?w=800&h=450&fit=crop",
    "https://images.unsplash.com/photo-1466978913421-dad2ebd01d17?w=800&h=450&fit=crop",
]

_CUISINE_POOLS: dict[str, list[str]] = {
    "italian": [
        "https://images.unsplash.com/photo-1565299624946-b28f40a0ae38?w=800&h=450&fit=crop",
        "https://images.unsplash.com/photo-1574071318508-1c0fd45d3381?w=800&h=450&fit=crop",
        "https://images.unsplash.com/photo-1598866594230-a7c127c75f20?w=800&h=450&fit=crop",
    ],
    "indian": [
        "https://images.unsplash.com/photo-1585937421612-70a008356fbe?w=800&h=450&fit=crop",
        "https://images.unsplash.com/photo-1565557623262-b51c2513a641?w=800&h=450&fit=crop",
        "https://images.unsplash.com/photo-1601050690597-df0568f70950?w=800&h=450&fit=crop",
    ],
    "chinese": [
        "https://images.unsplash.com/photo-1525755662778-989d07009066?w=800&h=450&fit=crop",
        "https://images.unsplash.com/photo-1563379926898-05f4575a58d8?w=800&h=450&fit=crop",
    ],
    "japanese": [
        "https://images.unsplash.com/photo-1579871517368-7351736f1171?w=800&h=450&fit=crop",
        "https://images.unsplash.com/photo-1611145348182-b180907be43a?w=800&h=450&fit=crop",
    ],
    "thai": [
        "https://images.unsplash.com/photo-1559314809-0d155014e29e?w=800&h=450&fit=crop",
    ],
    "mexican": [
        "https://images.unsplash.com/photo-1565299585323-38bd6e268cb4?w=800&h=450&fit=crop",
    ],
    "cafe": [
        "https://images.unsplash.com/photo-1495474472287-4d776bcdd023?w=800&h=450&fit=crop",
        "https://images.unsplash.com/photo-1509042239860-f550ce710b93?w=800&h=450&fit=crop",
    ],
    "seafood": [
        "https://images.unsplash.com/photo-1559847844-d7214261f2d0?w=800&h=450&fit=crop",
    ],
    "pizza": [
        "https://images.unsplash.com/photo-1513104890138-7c749659a591?w=800&h=450&fit=crop",
    ],
    "biryani": [
        "https://images.unsplash.com/photo-1563379091339-03b21ab4a4f8?w=800&h=450&fit=crop",
    ],
}

_CUISINE_KEYWORDS = sorted(_CUISINE_POOLS.keys(), key=len, reverse=True)


def _cuisine_key(cuisine: str) -> str | None:
    normalized = re.sub(r"\s+", " ", cuisine.casefold().strip())
    for keyword in _CUISINE_KEYWORDS:
        if keyword in normalized:
            return keyword
    return None


def pick_restaurant_image(restaurant_id: str, cuisine: str) -> str:
    """
    Return a stable placeholder image URL for a venue.

    The Hugging Face Zomato export does not include photos; we map cuisine tags
    to a curated stock pool and hash the restaurant id for variety.
    """
    key = _cuisine_key(cuisine)
    pool = _CUISINE_POOLS.get(key, _DEFAULT_POOL) if key else _DEFAULT_POOL
    digest = hashlib.sha256(restaurant_id.encode("utf-8")).hexdigest()
    index = int(digest[:8], 16) % len(pool)
    return pool[index]
