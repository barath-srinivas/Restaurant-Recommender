"""Streamlit UI styled to match TasteFinder Stitch mockups."""

from __future__ import annotations

import logging

import streamlit as st
from pydantic import ValidationError

from src.config import settings
from src.models.preferences import UserPreferences
from src.models.recommendation import RecommendationResponse
from src.models.restaurant import BudgetTier
from src.presentation import tastefinder_theme as tf
from src.services.recommendation_service import RecommendationService, get_recommendation_service

logger = logging.getLogger(__name__)

_LOCATION_SELECT = "— Select an area —"
_LOCATION_OTHER = "Other (type below)"


def resolve_area(selected: str, custom: str) -> str:
    if selected == _LOCATION_OTHER:
        return custom.strip()
    if selected in (_LOCATION_SELECT, ""):
        return ""
    return selected


def format_validation_errors(exc: ValidationError) -> str:
    messages: list[str] = []
    for error in exc.errors():
        field = ".".join(str(part) for part in error.get("loc", ()))
        msg = error.get("msg", "Invalid value")
        label = field.replace("_", " ").title() if field else "Input"
        messages.append(f"- **{label}:** {msg}")
    return "\n".join(messages)


def build_preferences(
    *,
    location: str,
    budget: BudgetTier,
    cuisine: str,
    min_rating: float,
    additional_preferences: str | None,
    top_k: int,
) -> UserPreferences:
    return UserPreferences(
        location=location,
        budget=budget,
        cuisine=cuisine,
        min_rating=min_rating,
        additional_preferences=additional_preferences or None,
        top_k=top_k,
    )


@st.cache_resource(show_spinner=False)
def _cached_service() -> RecommendationService:
    return get_recommendation_service()


def _render_sidebar(service: RecommendationService) -> None:
    with st.sidebar:
        tf.render_html_fragment(tf.render_sidebar_brand(), height=90)
        st.metric("Restaurants in dataset", f"{service.store.count():,}")
        st.metric("Areas available", len(service.store.get_areas()))
        st.caption("TasteFinder · AI restaurant discovery")


def _render_form(areas: list[str]) -> tuple[bool, dict | None]:
    area_options = [_LOCATION_SELECT, *areas, _LOCATION_OTHER]

    with st.form("tastefinder_form", clear_on_submit=False):
        col1, col2 = st.columns(2)
        with col1:
            area_choice = st.selectbox("Location", options=area_options, index=0)
            custom_area = ""
            if area_choice == _LOCATION_OTHER:
                custom_area = st.text_input(
                    "Custom area",
                    placeholder="e.g. Indiranagar, Koramangala, Bangalore",
                )
            budget = st.radio(
                "Budget",
                options=list(BudgetTier),
                format_func=lambda b: b.value.title(),
                horizontal=True,
            )
            cuisine = st.text_input(
                "Cuisine & tags",
                placeholder="e.g. Italian, North Indian",
            )

        with col2:
            min_rating = st.slider("Min rating", 0.0, 5.0, 3.5, 0.5)
            additional = st.text_area(
                "Additional context",
                placeholder="e.g. family-friendly, quick service, good for dates...",
                max_chars=500,
                height=100,
            )
            top_k = st.slider("Results", 1, 20, settings.default_top_k)
            show_summary = st.checkbox("Show AI summary", value=True)

        submitted = st.form_submit_button(
            "✨ Get recommendations",
            type="primary",
            use_container_width=True,
        )

    if not submitted:
        return False, None

    return True, {
        "location": resolve_area(area_choice, custom_area),
        "budget": budget,
        "cuisine": cuisine,
        "min_rating": min_rating,
        "additional_preferences": additional.strip() or None,
        "top_k": top_k,
        "show_summary": show_summary,
    }


def _render_results(response: RecommendationResponse, *, show_summary: bool, area_label: str) -> None:
    parts: list[str] = []
    if response.metadata.fallback:
        parts.append(tf.render_fallback_banner())
    if show_summary and response.summary:
        parts.append(tf.render_summary_card(response.summary))
    parts.append(
        tf.render_results_grid(response.recommendations, area_label=area_label or "Selected area")
    )
    parts.append(tf.render_search_details(response))

    tf.render_html_fragment("\n".join(parts))


def _render_empty(hints: list[str]) -> None:
    tf.render_html_fragment(tf.render_empty_state(hints), height=460)


def run_app() -> None:
    st.set_page_config(
        page_title="TasteFinder",
        page_icon="🍽️",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    tf.apply_global_theme()

    try:
        service = _cached_service()
    except FileNotFoundError as exc:
        st.error("Restaurant data is not loaded yet. Run `python -m src.main ingest` first.")
        st.caption(str(exc))
        return
    except Exception as exc:
        logger.exception("Failed to initialize recommendation service")
        st.error(f"Could not start the app: {exc}")
        return

    _render_sidebar(service)

    tf.render_html_fragment(
        tf.render_brand_header() + tf.render_hero(),
        height=200,
    )

    submitted, form_values = _render_form(service.store.get_areas())
    if not submitted or form_values is None:
        tf.render_html_fragment(tf.render_idle_state(), height=420)
        return

    try:
        preferences = build_preferences(
            location=form_values["location"],
            budget=form_values["budget"],
            cuisine=form_values["cuisine"],
            min_rating=form_values["min_rating"],
            additional_preferences=form_values["additional_preferences"],
            top_k=form_values["top_k"],
        )
    except ValidationError as exc:
        st.error("Please fix the following:")
        st.markdown(format_validation_errors(exc))
        return

    loading = st.empty()
    with loading.container():
        tf.render_html_fragment(tf.render_loading_state(), height=280)
        try:
            response = service.recommend(preferences)
        except Exception as exc:
            logger.exception("Recommendation request failed")
            st.error("Something went wrong while fetching recommendations. Please try again.")
            st.caption(str(exc))
            return
    loading.empty()

    if not response.recommendations:
        _render_empty(response.hints)
        return

    _render_results(
        response,
        show_summary=form_values["show_summary"],
        area_label=preferences.location,
    )


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    run_app()


if __name__ == "__main__":
    main()
