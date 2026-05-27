"""CLI entry point for the Zomato recommendation system."""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

from src.app.bootstrap import get_app_context
from src.config import settings
from src.filtering.filter_service import FilterService
from src.ingestion.pipeline import run_ingestion
from src.models import BudgetTier, RecommendationResponse, UserPreferences
from src.services.recommendation_service import RecommendationService, get_recommendation_service
from src.storage.restaurant_store import RestaurantStore

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


def cmd_ingest(force: bool) -> int:
    df = run_ingestion(force=force)
    print(f"Ingested {len(df)} restaurants -> {settings.parquet_path}")

    store = get_app_context().reload_store()
    thresholds = store.get_cost_thresholds()
    print(f"\nStore loaded: {store.count()} restaurants")
    print(f"Cost thresholds: P33={thresholds['p33']:.0f}, P66={thresholds['p66']:.0f}")
    print(f"Distinct areas: {len(store.get_areas())}")
    print("Top areas:", ", ".join(store.get_areas()[:5]), "...")

    print("\nSample rows:")
    print(
        df[["id", "name", "location", "cuisine", "rating", "cost", "budget_tier"]]
        .head(5)
        .to_string(index=False)
    )
    print("\nBudget tier distribution:")
    print(df["budget_tier"].value_counts().to_string())
    return 0


def _preferences_from_args(args: argparse.Namespace) -> UserPreferences:
    return UserPreferences(
        location=args.location,
        budget=args.budget,
        cuisine=args.cuisine,
        min_rating=args.min_rating,
        additional_preferences=args.additional,
        top_k=args.top_k,
    )


def _add_preference_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--location", required=True, help="City, e.g. Bangalore")
    parser.add_argument(
        "--budget",
        required=True,
        choices=[t.value for t in BudgetTier],
        help="Budget tier: low, medium, high",
    )
    parser.add_argument("--cuisine", required=True, help="Cuisine substring, e.g. Chinese")
    parser.add_argument("--min-rating", type=float, default=0.0, help="Minimum rating (0-5)")
    parser.add_argument("--additional", default=None, help="Extra preferences for Groq context")
    parser.add_argument(
        "--top-k",
        type=int,
        default=settings.default_top_k,
        help="Number of recommendations to return",
    )


def _print_recommendation_response(response: RecommendationResponse) -> None:
    if not response.recommendations and response.hints:
        print("No candidates matched.")
        print("\nHints:")
        for hint in response.hints:
            print(f"  - {hint}")
        return

    if response.summary:
        print(f"Summary: {response.summary}\n")

    for rec in response.recommendations:
        print(f"#{rec.rank} {rec.name}")
        print(f"   {rec.cuisine} | rating={rec.rating} | cost={rec.estimated_cost:.0f} (for two)")
        print(f"   {rec.explanation}\n")

    if response.metadata.fallback:
        print("(Used rating-based fallback — Groq ranking was unavailable.)")
    elif response.metadata.model:
        print(f"Model: {response.metadata.model}")
    print(f"Candidates considered: {response.metadata.candidate_count}")


def cmd_filter(args: argparse.Namespace) -> int:
    preferences = _preferences_from_args(args)
    store = get_app_context().get_store()
    result = FilterService(store).filter(preferences)

    if result.is_empty:
        print("No candidates matched.")
        print("\nHints:")
        for hint in result.hints:
            print(f"  - {hint}")
        return 0

    print(f"Found {len(result.candidates)} candidate(s):\n")
    for i, r in enumerate(result.candidates, start=1):
        print(
            f"{i}. {r.name} | {r.cuisine} | rating={r.rating} | "
            f"cost={r.cost:.0f} | tier={r.budget_tier.value}"
        )
    return 0


def cmd_recommend(args: argparse.Namespace) -> int:
    preferences = _preferences_from_args(args)
    service = get_recommendation_service()

    if not args.quiet:
        print("Loading restaurant data (cached after first run)...")

    response = service.recommend(preferences)

    if not response.recommendations and not response.hints:
        print("No recommendations returned.", file=sys.stderr)
        return 1

    if not response.recommendations:
        _print_recommendation_response(response)
        return 0

    if not args.quiet:
        print(f"Filtered {response.metadata.candidate_count} candidate(s); calling Groq...\n")

    _print_recommendation_response(response)
    return 0


def cmd_api(args: argparse.Namespace) -> int:
    import uvicorn

    from src.api.app import create_app
    from src.config import settings

    host = args.host or settings.api_host
    port = args.port or settings.api_port
    logger.info("Starting FastAPI at http://%s:%s", host, port)
    uvicorn.run(
        create_app,
        host=host,
        port=port,
        reload=args.reload,
        factory=True,
    )
    return 0


def cmd_ui(args: argparse.Namespace) -> int:
    import subprocess

    app_path = Path(__file__).resolve().parent / "presentation" / "streamlit_app.py"
    cmd = [
        sys.executable,
        "-m",
        "streamlit",
        "run",
        str(app_path),
        "--server.headless",
        "true" if args.headless else "false",
    ]
    if args.port:
        cmd.extend(["--server.port", str(args.port)])
    logger.info("Starting Streamlit UI at %s", app_path)
    return subprocess.call(cmd)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="AI-powered Zomato-style restaurant recommendations",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    ingest_parser = sub.add_parser("ingest", help="Download, preprocess, and cache restaurant data")
    ingest_parser.add_argument(
        "--force",
        action="store_true",
        help="Re-download and overwrite existing parquet cache",
    )

    filter_parser = sub.add_parser("filter", help="Filter restaurants by preferences (no LLM)")
    _add_preference_args(filter_parser)

    recommend_parser = sub.add_parser(
        "recommend",
        help="Full pipeline: filter + Groq-ranked recommendations",
    )
    _add_preference_args(recommend_parser)
    recommend_parser.add_argument(
        "--quiet",
        action="store_true",
        help="Suppress progress messages",
    )

    api_parser = sub.add_parser("api", help="Launch the FastAPI backend (for Next.js UI)")
    api_parser.add_argument("--host", default=None, help="Bind host (default: API_HOST or 0.0.0.0)")
    api_parser.add_argument("--port", type=int, default=None, help="Bind port (default: API_PORT or 8000)")
    api_parser.add_argument(
        "--reload",
        action="store_true",
        help="Enable auto-reload (development only)",
    )

    ui_parser = sub.add_parser("ui", help="Launch the legacy Streamlit web UI")
    ui_parser.add_argument(
        "--port",
        type=int,
        default=None,
        help="Streamlit server port (default: 8501)",
    )
    ui_parser.add_argument(
        "--headless",
        action="store_true",
        help="Run Streamlit in headless mode (no browser auto-open)",
    )

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "ingest":
        return cmd_ingest(force=args.force)

    if args.command == "filter":
        return cmd_filter(args)

    if args.command == "recommend":
        return cmd_recommend(args)

    if args.command == "api":
        return cmd_api(args)

    if args.command == "ui":
        return cmd_ui(args)

    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
