"""TasteFinder / Culinaria design tokens and HTML components (Stitch export)."""

from __future__ import annotations

import base64
import html

import streamlit as st
import streamlit.components.v1 as components

from src.models.recommendation import Recommendation, RecommendationResponse

# Culinaria design tokens — stitch_tastefinder_ai/culinaria/DESIGN.md
PRIMARY = "#b7122a"
PRIMARY_TINT = "#bb162c"
PRIMARY_FIXED = "#ffdad8"
BACKGROUND = "#f9f9f8"
SURFACE = "#f9f9f8"
SURFACE_LOWEST = "#ffffff"
SURFACE_CONTAINER_LOW = "#f3f4f3"
SURFACE_CONTAINER = "#eeeeed"
SURFACE_VARIANT = "#e2e2e2"
ON_SURFACE = "#1a1c1c"
SECONDARY = "#5f5e5e"
ON_SURFACE_VARIANT = "#5b403f"
TERTIARY_GOLD = "#ffba20"
TERTIARY_FIXED = "#ffdea8"
AI_BLOCK_BG = "#f9f9ff"

_CARD_GRADIENTS = (
    "linear-gradient(135deg, #ffdad8 0%, #f3f4f3 50%, #eeeeed 100%)",
    "linear-gradient(135deg, #ffdea8 0%, #f3f4f3 60%, #e8e8e7 100%)",
    "linear-gradient(135deg, #e4e2e1 0%, #f9f9f8 50%, #eeeeed 100%)",
    "linear-gradient(135deg, #ffdad8 20%, #ffffff 80%)",
    "linear-gradient(135deg, #ffdea8 10%, #f3f4f3 90%)",
)


def get_global_css() -> str:
    """Return raw CSS rules (no HTML wrapper) for parent-document injection."""
    return f"""
      @import url('https://fonts.googleapis.com/css2?family=DM+Sans:opsz,wght@9..40,400;500;600;700&family=Inter:wght@400;500;600;700&display=swap');
      @import url('https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:opsz,wght,FILL@0,1,wght@100..700&display=swap');

      :root {{
        --tf-primary: {PRIMARY};
        --tf-bg: {BACKGROUND};
        --tf-surface-lowest: {SURFACE_LOWEST};
        --tf-surface-container-low: {SURFACE_CONTAINER_LOW};
        --tf-surface-variant: {SURFACE_VARIANT};
        --tf-on-surface: {ON_SURFACE};
        --tf-secondary: {SECONDARY};
        --tf-gold: {TERTIARY_GOLD};
        --tf-primary-fixed: {PRIMARY_FIXED};
      }}

      .stApp {{
        background-color: var(--tf-bg) !important;
        font-family: 'Inter', sans-serif !important;
        color: var(--tf-on-surface) !important;
      }}

      header[data-testid="stHeader"] {{
        background: var(--tf-surface-lowest) !important;
        border-bottom: 1px solid var(--tf-surface-variant) !important;
      }}

      [data-testid="stSidebar"] {{
        background-color: var(--tf-surface-container-low) !important;
        border-right: 1px solid var(--tf-surface-variant) !important;
      }}

      [data-testid="stSidebar"] [data-testid="stMarkdown"] h1,
      [data-testid="stSidebar"] [data-testid="stMarkdown"] h2,
      [data-testid="stSidebar"] [data-testid="stMarkdown"] h3 {{
        font-family: 'DM Sans', sans-serif !important;
        color: var(--tf-primary) !important;
      }}

      .block-container {{
        padding-top: 1rem !important;
        max-width: 1280px !important;
      }}

      div[data-testid="stForm"] {{
        background: var(--tf-surface-lowest);
        border: 1px solid var(--tf-surface-variant);
        border-radius: 12px;
        padding: 1.25rem 1.5rem;
        box-shadow: 0 4px 20px rgba(26, 28, 28, 0.04);
      }}

      div[data-testid="stForm"] label {{
        font-family: 'Inter', sans-serif !important;
        font-size: 14px !important;
        font-weight: 600 !important;
        color: var(--tf-on-surface) !important;
      }}

      .stTextInput input, .stTextArea textarea, .stSelectbox [data-baseweb="select"] {{
        border-radius: 8px !important;
        border-color: var(--tf-surface-variant) !important;
        background: var(--tf-bg) !important;
      }}

      .stTextInput input:focus, .stTextArea textarea:focus {{
        border-color: var(--tf-primary) !important;
        box-shadow: 0 0 0 2px rgba(183, 18, 42, 0.15) !important;
      }}

      div[data-testid="stRadio"] > div {{
        flex-direction: row !important;
        gap: 0 !important;
        background: var(--tf-surface-container);
        border-radius: 9999px !important;
        padding: 4px !important;
        border: 1px solid var(--tf-surface-variant);
      }}

      div[data-testid="stRadio"] label {{
        background: transparent !important;
        border-radius: 9999px !important;
        padding: 8px 16px !important;
        margin: 0 !important;
        font-weight: 600 !important;
        font-size: 14px !important;
      }}

      div[data-testid="stRadio"] label[data-baseweb="radio"] {{
        border: none !important;
      }}

      div[data-testid="stRadio"] label:has(input:checked) {{
        background: white !important;
        color: var(--tf-on-surface) !important;
        box-shadow: 0 4px 20px rgba(26, 28, 28, 0.04) !important;
      }}

      .stButton > button[kind="primary"],
      .stButton > button[data-testid="baseButton-primary"] {{
        background-color: var(--tf-primary) !important;
        color: white !important;
        border: none !important;
        border-radius: 8px !important;
        height: 48px !important;
        font-weight: 600 !important;
        font-family: 'Inter', sans-serif !important;
        box-shadow: 0 2px 8px rgba(183, 18, 42, 0.25) !important;
      }}

      .stButton > button[kind="primary"]:hover {{
        background-color: {PRIMARY_TINT} !important;
      }}

      div[data-testid="stMetric"] {{
        background: var(--tf-surface-lowest);
        border: 1px solid var(--tf-surface-variant);
        border-radius: 8px;
        padding: 0.75rem 1rem;
      }}

      div[data-testid="stMetric"] label {{
        color: var(--tf-secondary) !important;
        font-size: 12px !important;
      }}

      div[data-testid="stMetric"] [data-testid="stMetricValue"] {{
        font-family: 'DM Sans', sans-serif !important;
        color: var(--tf-primary) !important;
      }}

      .material-symbols-outlined {{
        font-family: 'Material Symbols Outlined';
        font-weight: normal;
        font-style: normal;
        font-size: 24px;
        line-height: 1;
        vertical-align: middle;
      }}
      .material-symbols-outlined.fill {{
        font-variation-settings: 'FILL' 1, 'wght' 400, 'GRAD' 0, 'opsz' 24;
      }}

      .tf-brand-header {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 0 0 1.5rem 0;
        border-bottom: 1px solid var(--tf-surface-variant);
        margin-bottom: 1.5rem;
      }}
      .tf-logo {{
        font-family: 'DM Sans', sans-serif;
        font-size: 24px;
        font-weight: 700;
        color: var(--tf-primary);
        letter-spacing: -0.02em;
      }}
      .tf-hero h1 {{
        font-family: 'DM Sans', sans-serif;
        font-size: clamp(28px, 4vw, 48px);
        font-weight: 700;
        line-height: 1.15;
        letter-spacing: -0.02em;
        color: var(--tf-on-surface);
        margin: 0 0 0.5rem 0;
      }}
      .tf-hero p {{
        font-size: 18px;
        line-height: 28px;
        color: var(--tf-secondary);
        margin: 0 0 1.5rem 0;
        max-width: 42rem;
      }}
      .tf-form-accent {{
        position: relative;
      }}
      .tf-form-accent .tf-sparkle {{
        position: absolute;
        top: 0;
        right: 0;
        color: var(--tf-gold);
        opacity: 0.5;
        pointer-events: none;
      }}
      .tf-idle {{
        text-align: center;
        padding: 3rem 1rem;
      }}
      .tf-idle-icon {{
        width: 12rem;
        height: 12rem;
        margin: 0 auto 1rem;
        border-radius: 50%;
        background: var(--tf-surface-container);
        display: flex;
        align-items: center;
        justify-content: center;
        opacity: 0.85;
      }}
      .tf-idle h3 {{
        font-family: 'DM Sans', sans-serif;
        font-size: 24px;
        font-weight: 600;
        margin: 0 0 0.5rem;
      }}
      .tf-idle p {{
        color: var(--tf-secondary);
        max-width: 24rem;
        margin: 0 auto;
      }}
      .tf-summary-card {{
        background: var(--tf-primary-fixed);
        border: 1px solid #e4bebc;
        border-radius: 12px;
        padding: 1rem 1.25rem;
        display: flex;
        gap: 1rem;
        align-items: flex-start;
        margin-bottom: 1.5rem;
        box-shadow: 0 2px 8px rgba(26, 28, 28, 0.03);
      }}
      .tf-summary-card .tf-summary-icon {{
        background: white;
        border-radius: 50%;
        padding: 8px;
        box-shadow: 0 2px 8px rgba(26, 28, 28, 0.06);
        flex-shrink: 0;
      }}
      .tf-summary-card h2 {{
        font-size: 12px;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: var(--tf-primary);
        margin: 0 0 0.35rem 0;
      }}
      .tf-summary-card p {{
        margin: 0;
        font-size: 18px;
        line-height: 28px;
        color: #5b403f;
      }}
      .tf-fallback-banner {{
        background: var(--tf-tertiary-fixed, {TERTIARY_FIXED});
        border-bottom: 1px solid rgba(255, 186, 32, 0.3);
        padding: 0.75rem 1rem;
        display: flex;
        align-items: center;
        gap: 0.75rem;
        margin-bottom: 1.5rem;
        border-radius: 8px;
      }}
      .tf-fallback-banner p {{
        margin: 0;
        font-size: 16px;
        color: #271900;
      }}
      .tf-results-grid {{
        display: grid;
        grid-template-columns: 1fr;
        gap: 16px;
        margin-bottom: 2rem;
      }}
      @media (min-width: 768px) {{
        .tf-results-grid {{
          grid-template-columns: repeat(2, 1fr);
        }}
      }}
      @media (min-width: 1200px) {{
        .tf-results-grid {{
          grid-template-columns: repeat(3, 1fr);
        }}
        .tf-card-featured {{
          grid-column: span 2;
        }}
      }}
      .tf-card {{
        background: var(--tf-surface-lowest);
        border: 1px solid var(--tf-surface-variant);
        border-radius: 12px;
        overflow: hidden;
        box-shadow: 0 4px 20px rgba(26, 28, 28, 0.04);
        display: flex;
        flex-direction: column;
        transition: box-shadow 0.2s ease;
      }}
      .tf-card:hover {{
        box-shadow: 0 8px 32px rgba(26, 28, 28, 0.08);
      }}
      .tf-card-media {{
        position: relative;
        aspect-ratio: 16 / 9;
        background-size: cover;
        background-position: center;
      }}
      .tf-rank-badge {{
        position: absolute;
        top: 12px;
        left: 12px;
        width: 32px;
        height: 32px;
        border-radius: 50%;
        background: var(--tf-primary);
        color: white;
        font-family: 'DM Sans', sans-serif;
        font-weight: 700;
        font-size: 16px;
        display: flex;
        align-items: center;
        justify-content: center;
        box-shadow: 0 2px 8px rgba(0,0,0,0.15);
      }}
      .tf-rating-badge {{
        position: absolute;
        top: 12px;
        right: 12px;
        background: var(--tf-gold);
        color: #271900;
        padding: 4px 12px;
        border-radius: 9999px;
        font-size: 14px;
        font-weight: 600;
        display: flex;
        align-items: center;
        gap: 4px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
      }}
      .tf-card-body {{
        padding: 1rem;
        flex: 1;
      }}
      .tf-card-body h3 {{
        font-family: 'DM Sans', sans-serif;
        font-size: 24px;
        font-weight: 600;
        margin: 0 0 0.35rem 0;
        color: var(--tf-on-surface);
      }}
      .tf-card-location {{
        color: var(--tf-secondary);
        font-size: 16px;
        display: flex;
        align-items: center;
        gap: 4px;
        margin: 0 0 0.75rem 0;
      }}
      .tf-card-tags {{
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        align-items: center;
      }}
      .tf-cuisine-chip {{
        background: var(--tf-surface-container);
        color: var(--tf-on-surface-variant);
        padding: 4px 8px;
        border-radius: 4px;
        font-size: 12px;
        font-weight: 500;
      }}
      .tf-cost {{
        font-size: 16px;
        font-weight: 500;
        color: var(--tf-on-surface-variant);
      }}
      .tf-ai-block {{
        background: var(--tf-surface-container-low);
        border-top: 1px solid var(--tf-surface-variant);
        padding: 12px;
        display: flex;
        gap: 12px;
        align-items: flex-start;
      }}
      .tf-ai-block p {{
        margin: 0;
        font-size: 14px;
        font-style: italic;
        color: var(--tf-on-surface-variant);
        line-height: 1.5;
      }}
      .tf-empty-state {{
        text-align: center;
        max-width: 28rem;
        margin: 2rem auto;
        padding: 2rem;
        background: var(--tf-surface-lowest);
        border: 1px solid var(--tf-surface-variant);
        border-radius: 12px;
        box-shadow: 0 4px 20px rgba(26, 28, 28, 0.04);
      }}
      .tf-empty-icon {{
        width: 96px;
        height: 96px;
        margin: 0 auto 1.5rem;
        border-radius: 50%;
        background: var(--tf-surface-container-low);
        display: flex;
        align-items: center;
        justify-content: center;
        position: relative;
        color: var(--tf-secondary);
      }}
      .tf-empty-state h2 {{
        font-family: 'DM Sans', sans-serif;
        font-size: 24px;
        font-weight: 700;
        margin: 0 0 0.75rem;
      }}
      .tf-empty-state ul {{
        text-align: left;
        color: var(--tf-secondary);
        margin: 0 0 1.5rem;
        padding-left: 1.25rem;
      }}
      .tf-loading-overlay {{
        background: rgba(249, 249, 248, 0.85);
        border: 1px solid var(--tf-surface-variant);
        border-radius: 16px;
        padding: 2rem;
        text-align: center;
        max-width: 24rem;
        margin: 2rem auto;
        box-shadow: 0 8px 32px rgba(26, 28, 28, 0.08);
      }}
      .tf-loading-overlay h2 {{
        font-family: 'DM Sans', sans-serif;
        font-size: 24px;
        font-weight: 600;
        margin: 1rem 0 0.5rem;
      }}
      .tf-loading-overlay p {{
        color: var(--tf-secondary);
        font-size: 14px;
        font-weight: 600;
        animation: tf-pulse 2s ease-in-out infinite;
      }}
      @keyframes tf-pulse {{
        0%, 100% {{ opacity: 1; }}
        50% {{ opacity: 0.5; }}
      }}
      .tf-spinner {{
        width: 64px;
        height: 64px;
        margin: 0 auto;
        border: 3px solid rgba(183, 18, 42, 0.2);
        border-top-color: var(--tf-primary);
        border-radius: 50%;
        animation: tf-spin 1s linear infinite;
      }}
      @keyframes tf-spin {{
        to {{ transform: rotate(360deg); }}
      }}
      .tf-sidebar-brand {{
        font-family: 'DM Sans', sans-serif;
        font-size: 20px;
        font-weight: 700;
        color: var(--tf-primary);
        margin-bottom: 0.25rem;
      }}
      .tf-sidebar-sub {{
        font-size: 14px;
        color: var(--tf-secondary);
        margin-bottom: 1.5rem;
        padding-bottom: 1rem;
        border-bottom: 1px solid var(--tf-surface-variant);
      }}
      #MainMenu, footer, header[data-testid="stHeader"] {{
        visibility: hidden;
      }}
      header[data-testid="stHeader"] {{
        height: 0 !important;
        min-height: 0 !important;
      }}
    """


def apply_global_theme() -> None:
    css_b64 = base64.b64encode(get_global_css().encode("utf-8")).decode()
    components.html(
        f"""
        <script>
        (function() {{
            const doc = window.parent.document;
            let style = doc.getElementById("tf-theme-style");
            if (!style) {{
                style = doc.createElement("style");
                style.id = "tf-theme-style";
                doc.head.appendChild(style);
            }}
            style.textContent = atob("{css_b64}");
        }})();
        </script>
        """,
        height=0,
        width=0,
    )


def estimate_results_height(recommendation_count: int, *, include_summary: bool = False) -> int:
    """Estimate iframe height for the results grid."""
    rows = max(1, (recommendation_count + 1) // 2)
    base = rows * 440 + 120
    if include_summary:
        base += 140
    return min(2600, max(480, base))


def build_html_document(body: str) -> str:
    """Wrap a TasteFinder HTML fragment in a self-contained mini-document."""
    css = get_global_css()
    return f"""<!DOCTYPE html>
<html lang="en"><head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<style>
{css}
html, body {{
  margin: 0;
  padding: 0;
  background: {BACKGROUND};
  color: {ON_SURFACE};
  font-family: 'Inter', sans-serif;
}}
</style>
</head>
<body>{body}</body>
</html>"""


def render_html_fragment(
    body: str,
    *,
    height: int | None = None,
    scrolling: bool = False,
) -> None:
    """
    Render TasteFinder HTML (Streamlit 1.57+ escapes complex HTML in markdown).

    Uses st.html for auto-sized blocks; components.html when a fixed iframe height is needed.
    """
    document = build_html_document(body)
    if height is not None:
        components.html(document, height=height, scrolling=scrolling)
    else:
        st.html(document)


def render_brand_header() -> str:
    return """
    <div class="tf-brand-header">
      <div class="tf-logo">TasteFinder</div>
      <div style="display:flex;gap:8px;color:#b7122a;">
        <span class="material-symbols-outlined">auto_awesome</span>
      </div>
    </div>
    """


def render_hero() -> str:
    return """
    <div class="tf-hero">
      <h1>Find your next favorite.</h1>
      <p>Personalized picks from real Zomato data — filtered by you, ranked by AI.</p>
    </div>
    """


def render_form_sparkle_accent() -> str:
    return """
    <div class="tf-form-accent">
      <span class="tf-sparkle material-symbols-outlined">auto_awesome</span>
    </div>
    """


def render_idle_state() -> str:
    return """
    <div class="tf-idle">
      <div class="tf-idle-icon">
        <span class="material-symbols-outlined" style="font-size:64px;">restaurant_menu</span>
      </div>
      <h3>Set your preferences to begin</h3>
      <p>Our AI analyzes thousands of data points to find the perfect dining spot based on your exact criteria.</p>
    </div>
    """


def render_loading_state() -> str:
    return """
    <div class="tf-loading-overlay">
      <div class="tf-spinner"></div>
      <span class="material-symbols-outlined fill" style="color:#b7122a;font-size:20px;margin-top:-40px;display:block;">auto_awesome</span>
      <h2>Finding and ranking restaurants...</h2>
      <p>Filtering matches → Asking AI → Preparing your list</p>
    </div>
    """


def render_summary_card(summary: str) -> str:
    text = html.escape(summary)
    return f"""
    <div class="tf-summary-card">
      <div class="tf-summary-icon">
        <span class="material-symbols-outlined fill" style="color:#b7122a;">auto_awesome</span>
      </div>
      <div>
        <h2>AI Match Summary</h2>
        <p>{text}</p>
      </div>
    </div>
    """


def render_fallback_banner() -> str:
    return """
    <div class="tf-fallback-banner">
      <span class="material-symbols-outlined fill" style="color:#795600;">warning</span>
      <p><strong>AI ranking unavailable</strong> — showing top-rated matches from your filters.</p>
    </div>
    """


def render_empty_state(hints: list[str]) -> str:
    hint_items = "".join(f"<li>{html.escape(h)}</li>" for h in hints)
    if not hint_items:
        hint_items = (
            "<li>Try a different neighborhood (e.g. Indiranagar, Koramangala, HSR)</li>"
            "<li>Lower minimum rating or relax budget</li>"
            "<li>Use a broader cuisine (e.g. Indian)</li>"
        )
    return f"""
    <div class="tf-empty-state">
      <div class="tf-empty-icon">
        <span class="material-symbols-outlined" style="font-size:48px;">search</span>
        <span class="material-symbols-outlined fill" style="font-size:28px;position:absolute;bottom:8px;right:8px;color:#b7122a;background:white;border-radius:50%;padding:2px;">restaurant</span>
      </div>
      <h2>No restaurants match</h2>
      <p style="color:#5f5e5e;margin-bottom:1rem;">Try relaxing your area, cuisine, minimum rating, or budget filters.</p>
      <ul>{hint_items}</ul>
    </div>
    """


def _card_gradient(rank: int) -> str:
    return _CARD_GRADIENTS[(rank - 1) % len(_CARD_GRADIENTS)]


def render_recommendation_card(rec: Recommendation, *, area_label: str, featured: bool = False) -> str:
    name = html.escape(rec.name)
    cuisine = html.escape(rec.cuisine)
    area = html.escape(area_label)
    explanation = html.escape(rec.explanation)
    cost = html.escape(f"₹{rec.estimated_cost:,.0f} for two")
    rating = f"{rec.rating:.1f}"
    featured_class = " tf-card-featured" if featured else ""
    gradient = _card_gradient(rec.rank)
    if rec.image_url:
        safe_url = html.escape(rec.image_url, quote=True)
        media_style = (
            f"background-image:url('{safe_url}');background-size:cover;background-position:center;"
        )
    else:
        media_style = f"background:{gradient};"

    return f"""
    <article class="tf-card{featured_class}">
      <div class="tf-card-media" style="{media_style}">
        <div class="tf-rank-badge">{rec.rank}</div>
        <div class="tf-rating-badge">
          <span>{rating}</span>
          <span class="material-symbols-outlined fill" style="font-size:16px;">star</span>
        </div>
      </div>
      <div class="tf-card-body">
        <h3>{name}</h3>
        <p class="tf-card-location">
          <span class="material-symbols-outlined" style="font-size:18px;">location_on</span>
          {area}
        </p>
        <div class="tf-card-tags">
          <span class="tf-cuisine-chip">{cuisine}</span>
          <span class="tf-cost">{cost}</span>
        </div>
      </div>
      <div class="tf-ai-block">
        <span class="material-symbols-outlined" style="color:#b7122a;font-size:20px;">auto_awesome</span>
        <p>{explanation}</p>
      </div>
    </article>
    """


def render_results_grid(
    recommendations: list[Recommendation],
    *,
    area_label: str,
) -> str:
    cards = []
    for rec in recommendations:
        featured = rec.rank == 1 and len(recommendations) > 1
        cards.append(render_recommendation_card(rec, area_label=area_label, featured=featured))
    inner = "\n".join(cards)
    return f'<div class="tf-results-grid">{inner}</div>'


def render_search_details(response: RecommendationResponse) -> str:
    filters = response.metadata.filters_applied
    query_parts = [
        str(filters.get("cuisine", "")),
        str(filters.get("location", "")),
        f"{filters.get('budget', '')} budget".strip(),
    ]
    query = html.escape(", ".join(p for p in query_parts if p))
    location = html.escape(str(filters.get("location", "—")))
    budget = html.escape(str(filters.get("budget", "—")))
    model = html.escape(str(response.metadata.model or "Groq (fallback)"))
    count = response.metadata.candidate_count

    return f"""
    <details style="background:#fff;border:1px solid #e2e2e2;border-radius:12px;padding:0;margin-top:2rem;">
      <summary style="padding:1rem;cursor:pointer;font-family:'DM Sans',sans-serif;font-weight:600;display:flex;align-items:center;gap:8px;list-style:none;">
        <span class="material-symbols-outlined" style="color:#5f5e5e;">info</span>
        Search details
        <span class="material-symbols-outlined" style="margin-left:auto;color:#5f5e5e;">expand_more</span>
      </summary>
      <div style="padding:0 1rem 1rem;border-top:1px solid #e2e2e2;display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:1rem;font-size:14px;color:#5f5e5e;">
        <div><span style="font-size:12px;font-weight:600;text-transform:uppercase;color:#5b403f;">Query</span><p style="color:#1a1c1c;margin:4px 0 0;">{query}</p></div>
        <div><span style="font-size:12px;font-weight:600;text-transform:uppercase;color:#5b403f;">Area</span><p style="color:#1a1c1c;margin:4px 0 0;">{location}</p></div>
        <div><span style="font-size:12px;font-weight:600;text-transform:uppercase;color:#5b403f;">Budget</span><p style="color:#1a1c1c;margin:4px 0 0;">{budget}</p></div>
        <div><span style="font-size:12px;font-weight:600;text-transform:uppercase;color:#5b403f;">Candidates</span><p style="color:#1a1c1c;margin:4px 0 0;">{count}</p></div>
        <div><span style="font-size:12px;font-weight:600;text-transform:uppercase;color:#5b403f;">Model</span><p style="color:#1a1c1c;margin:4px 0 0;">{model}</p></div>
      </div>
    </details>
    """


def render_sidebar_brand() -> str:
    return """
    <div class="tf-sidebar-brand">TasteFinder Pro</div>
    <div class="tf-sidebar-sub">AI Search Configuration</div>
    """
