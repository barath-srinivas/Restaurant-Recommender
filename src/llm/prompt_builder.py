"""Construct grounded prompts for Groq ranking."""

from __future__ import annotations

import json

from src.llm.client import ChatMessage
from src.models.preferences import UserPreferences
from src.models.restaurant import Restaurant

SYSTEM_PROMPT = """You are a restaurant recommendation assistant for a Zomato-style app.

Rules:
- Recommend ONLY from the numbered candidate list provided by the user.
- Never invent restaurants or restaurant_id values.
- Use only facts from the candidate data (name, rating, cost, cuisine, location).
- Respect the user's preferences when ranking and explaining.
- Respond with valid JSON only, no markdown fences or extra text.

Output JSON schema:
{{
  "recommendations": [
    {{"restaurant_id": "<id from list>", "rank": 1, "explanation": "<why it fits>"}}
  ],
  "summary": "<optional one-line overview of top picks>"
}}

Include at most {top_k} items in recommendations, ranked 1 (best) to N."""


class PromptBuilder:
    def build_messages(
        self,
        candidates: list[Restaurant],
        preferences: UserPreferences,
    ) -> list[ChatMessage]:
        system = SYSTEM_PROMPT.format(top_k=preferences.top_k)
        user_content = self._build_user_content(candidates, preferences)
        return [
            ChatMessage(role="system", content=system),
            ChatMessage(role="user", content=user_content),
        ]

    def _build_user_content(
        self,
        candidates: list[Restaurant],
        preferences: UserPreferences,
    ) -> str:
        prefs = {
            "location": preferences.location,
            "budget": preferences.budget.value,
            "cuisine": preferences.cuisine,
            "min_rating": preferences.min_rating,
            "additional_preferences": preferences.additional_preferences,
            "top_k": preferences.top_k,
        }

        lines = [
            "## User preferences",
            json.dumps(prefs, indent=2),
            "",
            "## Candidate restaurants (use restaurant_id exactly as shown)",
        ]
        for index, restaurant in enumerate(candidates, start=1):
            lines.append(
                f"{index}. restaurant_id={restaurant.id!r} | name={restaurant.name!r} | "
                f"area={restaurant.area!r} | city={restaurant.location!r} | "
                f"cuisine={restaurant.cuisine!r} | rating={restaurant.rating} | "
                f"cost_for_two={restaurant.cost} | budget_tier={restaurant.budget_tier.value}"
            )

        lines.extend(
            [
                "",
                f"Rank the top {preferences.top_k} restaurants for this user and explain each pick.",
            ]
        )
        return "\n".join(lines)
