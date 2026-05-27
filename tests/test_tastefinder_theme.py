"""Tests for TasteFinder HTML rendering helpers."""

from unittest.mock import patch

from src.models.recommendation import Recommendation
from src.presentation.tastefinder_theme import (
    render_html_fragment,
    render_recommendation_card,
    render_summary_card,
)


class TestRenderHtmlFragment:
    def test_results_use_st_html_without_iframe(self) -> None:
        rec = Recommendation(
            rank=1,
            restaurant_id="x",
            name="Whooppeezz",
            cuisine="Italian",
            rating=4.0,
            estimated_cost=800,
            explanation="Great",
            url="http://example.com",
        )
        body = render_summary_card("Top picks") + render_recommendation_card(
            rec, area_label="BTM"
        )

        with (
            patch("src.presentation.tastefinder_theme.st.html") as mock_html,
            patch("src.presentation.tastefinder_theme.components.html") as mock_comp,
        ):
            render_html_fragment(body)

        mock_html.assert_called_once()
        mock_comp.assert_not_called()
        document = mock_html.call_args[0][0]
        assert '<article class="tf-card' in document
        assert "Whooppeezz" in document
        assert "tf-summary-card" in document

    def test_fixed_height_uses_components_html(self) -> None:
        with (
            patch("src.presentation.tastefinder_theme.st.html") as mock_html,
            patch("src.presentation.tastefinder_theme.components.html") as mock_comp,
        ):
            render_html_fragment("<div>sidebar</div>", height=90)

        mock_comp.assert_called_once()
        mock_html.assert_not_called()
