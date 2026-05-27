import pytest

from src.llm.response_parser import ResponseParser

VALID_JSON = """
{
  "recommendations": [
    {"restaurant_id": "id-a", "rank": 2, "explanation": "Good Chinese food."},
    {"restaurant_id": "id-b", "rank": 1, "explanation": "Best fit."}
  ],
  "summary": "Great options in Bangalore."
}
"""

ALLOWED = {"id-a", "id-b"}


class TestResponseParser:
    def test_parses_valid_json(self):
        result = ResponseParser().parse(VALID_JSON, ALLOWED, top_k=5)
        assert len(result.recommendations) == 2
        assert result.recommendations[0].restaurant_id == "id-b"
        assert result.recommendations[0].rank == 1
        assert result.summary == "Great options in Bangalore."

    def test_parses_json_in_markdown_fence(self):
        fenced = f"```json\n{VALID_JSON}\n```"
        result = ResponseParser().parse(fenced, ALLOWED, top_k=5)
        assert len(result.recommendations) == 2

    def test_rejects_hallucinated_id(self):
        bad = """
        {
          "recommendations": [
            {"restaurant_id": "fake-id", "rank": 1, "explanation": "Nope."},
            {"restaurant_id": "id-a", "rank": 2, "explanation": "Ok."}
          ]
        }
        """
        result = ResponseParser().parse(bad, ALLOWED, top_k=5)
        assert len(result.recommendations) == 1
        assert result.recommendations[0].restaurant_id == "id-a"

    def test_malformed_json_raises(self):
        with pytest.raises(ValueError, match="JSON"):
            ResponseParser().parse("not json at all", ALLOWED, top_k=5)

    def test_no_valid_ids_raises(self):
        with pytest.raises(ValueError, match="No valid"):
            ResponseParser().parse(
                '{"recommendations": [{"restaurant_id": "x", "rank": 1, "explanation": "y"}]}',
                ALLOWED,
                top_k=5,
            )

    def test_truncates_to_top_k(self):
        payload = {
            "recommendations": [
                {"restaurant_id": "id-a", "rank": 1, "explanation": "a"},
                {"restaurant_id": "id-b", "rank": 2, "explanation": "b"},
            ]
        }
        import json

        result = ResponseParser().parse(json.dumps(payload), ALLOWED, top_k=1)
        assert len(result.recommendations) == 1

    def test_accepts_canonical_url_without_query_params(self):
        allowed = {
            "https://zomato.com/venue?context=abc",
            "id-b",
        }
        payload = {
            "recommendations": [
                {
                    "restaurant_id": "https://zomato.com/venue",
                    "rank": 1,
                    "explanation": "Matched via canonical URL.",
                }
            ]
        }
        import json

        result = ResponseParser().parse(json.dumps(payload), allowed, top_k=5)
        assert len(result.recommendations) == 1
        assert result.recommendations[0].restaurant_id == "https://zomato.com/venue?context=abc"
