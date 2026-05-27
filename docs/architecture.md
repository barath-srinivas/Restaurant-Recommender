# Architecture: AI-Powered Restaurant Recommendation System

This document describes the technical architecture for the Zomato-inspired restaurant recommendation service defined in [context.md](./context.md). It maps each requirement to concrete components, data flows, and interfaces.

---

## 1. Goals and Constraints

| Goal | Architectural implication |
|------|---------------------------|
| Personalized recommendations from real data | Offline or startup dataset load; in-memory or indexed store for fast filtering |
| User preferences (location, budget, cuisine, rating, extras) | Validated input schema; deterministic pre-filter before LLM |
| LLM for ranking and explanations | Structured prompt with bounded candidate set; parseable LLM output |
| Clear results for the user | Stable response DTO; UI or CLI renderer |

**Non-goals (initial version):** user accounts, real-time Zomato API sync, payment, or delivery tracking.

---

## 2. High-Level Architecture

The system follows a **pipeline architecture**: ingest once, filter deterministically, reason with an LLM, then render.

```mermaid
flowchart TB
    subgraph External
        HF[(Hugging Face Dataset)]
        LLM[(Groq API)]
    end

    subgraph Application
        UI[Presentation Layer]
        API[Application / API Layer]
        ING[Data Ingestion Module]
        STORE[(Restaurant Store)]
        FILTER[Filter & Prepare Module]
        PROMPT[Prompt Builder]
        ENGINE[Recommendation Engine]
        RENDER[Output Formatter]
    end

    HF -->|download & preprocess| ING
    ING --> STORE
    UI -->|user preferences| API
    API --> FILTER
    STORE --> FILTER
    FILTER -->|candidate restaurants JSON| PROMPT
    PROMPT --> ENGINE
    ENGINE -->|chat completion| LLM
    LLM --> ENGINE
    ENGINE -->|ranked + explanations| RENDER
    RENDER --> API
    API --> UI
```

---

## 3. Layered Component Model

### 3.1 Presentation Layer

**Responsibility:** Collect preferences and display recommendations.

| Concern | Detail |
|---------|--------|
| Inputs | Location, budget tier, cuisine, minimum rating, free-text extras |
| Outputs | Top-N cards: name, cuisine, rating, cost, AI explanation |
| Options | **Next.js** (primary), CLI, legacy Streamlit, or any REST client |

**Validation at the edge:**

- **Area / location:** non-empty string; Next.js (and legacy Streamlit) dropdown populated from `GET /api/areas` → `RestaurantStore.get_areas()` (neighborhood names such as Bellandur, Domlur, HSR — not address fragments like `"Near Sakra World Hospital"`). Custom text still allowed for partial area or city search.
- Budget: enum `low | medium | high` mapped to cost ranges from data statistics
- Cuisine: string or multi-select; normalized (trim, case-fold)
- Minimum rating: numeric within dataset bounds (e.g. 0–5)
- Extras: optional string passed through to LLM context only

### 3.2 Application / API Layer

**Responsibility:** Orchestrate the recommendation request lifecycle.

```
POST /recommend
  → validate(UserPreferences)
  → candidates = filter(preferences)
  → if empty: return friendly empty state
  → llmResult = recommend(candidates, preferences)
  → return formatRecommendations(llmResult, candidates)
```

Single entry point keeps testing simple and avoids duplicating orchestration in UI and scripts.

### 3.3 Data Ingestion Module

**Responsibility:** Load and normalize the [Zomato Hugging Face dataset](https://huggingface.co/datasets/ManikaSaini/zomato-restaurant-recommendation).

| Step | Action |
|------|--------|
| Load | `datasets.load_dataset(...)` or cached parquet after first run |
| Select fields | Map raw columns → canonical schema (see §5). HF `location` → `area`; city parsed from `address` → `location` |
| Clean | Drop/fix nulls; normalize cuisine strings; parse ratings and cost |
| Identity | Set `id` to **canonical Zomato URL** (strip `?context=…` query params) so the same venue is not stored multiple times |
| Dedupe | After cleaning: drop duplicate `id`, then duplicate `(name, area)` keeping highest `rating` |
| Enrich | Derive `budget_tier` from cost percentiles if not present |
| Persist | Parquet cache for repeat startups |

**Run mode:** Batch at application startup or via a one-off `ingest` CLI command.

### 3.4 Restaurant Store

**Responsibility:** Fast read access for filtering.

| Approach | When to use |
|----------|-------------|
| In-memory pandas/polars | Prototype; dataset size modest |
| SQLite + indexes on `location`, `cuisine` | Local app with predictable queries |
| Parquet + lazy scan | Larger exports; still single-machine |

No write path after ingestion in v1.

**Store metadata exposed to filter and UI:**

| Method | Purpose |
|--------|---------|
| `get_areas()` | Distinct neighborhood names for UI dropdown and area-level filtering |
| `get_locations()` | Distinct city names (derived from address) for diagnostics / city-wide search |
| `get_cost_thresholds()` | P33 / P66 for budget tier filtering |

### 3.5 Filter & Prepare Module (Integration Layer)

**Responsibility:** Deterministic narrowing before LLM calls (cost control + grounding).

**Filter pipeline (sequential):**

1. **Area / location** — match user `UserPreferences.location` against restaurant rows via `restaurant_matches_location()` (`src/utils/location.py`):
   - Exact match on **`area`** (primary — e.g. `"Bellandur"`, `"Domlur"`)
   - Exact match on **`location`** (city — e.g. `"Bangalore"` for city-wide search)
   - Substring match on **`area`** when query length ≥ 3 (e.g. `"Koramangala"` → all Koramangala blocks)
   - City alias normalization (`Bengaluru` → `Bangalore`)
2. **Minimum rating** — `rating >= min_rating`
3. **Cuisine** — substring or token match on cuisine field (handles multi-cuisine strings)
4. **Budget** — map user tier to cost range using dataset-derived thresholds:

   | Tier | Typical rule (calibrated at ingest) |
   |------|-------------------------------------|
   | low | cost ≤ P33 |
   | medium | P33 < cost ≤ P66 |
   | high | cost > P66 |

5. **Dedupe venues** — collapse duplicate rows by canonical URL and `(name, area)`, keeping highest rating (`src/utils/restaurant_id.py`)
6. **Cap candidates** — e.g. top 20–50 by rating to fit context window

**Output:** List of unique `Restaurant` objects (JSON-serializable) for the prompt builder.

If zero matches: short-circuit with suggestions (relax cuisine, lower rating, change budget) without calling the LLM.

### 3.6 Prompt Builder

**Responsibility:** Construct a consistent, grounded prompt.

**Prompt structure:**

1. **System** — Role: restaurant advisor; rules: only recommend from provided list; cite facts from data; no invented restaurants
2. **User context** — Serialized preferences including `additional_preferences`
3. **Candidate block** — Numbered list with id, name, **area**, city (`location`), cuisine, rating, cost
4. **Task** — Rank top K; for each: fit score reasoning; optional one-line summary across picks

**Design choices:**

- Include stable `restaurant_id` in each line so the parser can join LLM output back to structured fields
- Request JSON or markdown table in the reply for reliable parsing
- Temperature low (0.2–0.4) for stable rankings

### 3.7 Recommendation Engine (LLM)

**Responsibility:** Rank, explain, optionally summarize.

| Function | Input | Output |
|----------|-------|--------|
| `rank_and_explain` | candidates, preferences | Ordered list with explanations |
| `summarize` (optional) | top picks | Single paragraph overview |

**Provider (Phase P4): [Groq](https://console.groq.com/) only**

This project does **not** use OpenAI. Ranking and explanations call Groq’s API via the official [`groq`](https://github.com/groq/groq-python) Python SDK.

```text
LLMClient (interface)
  └── complete(messages, config) → str
        └── GroqClient  →  Groq chat.completions API
```

Default model: `llama-3.3-70b-versatile` (fast inference; strong enough for ranking + short explanations). Override via `GROQ_MODEL`.

**Resilience:**

- Timeout and retry with backoff
- Fallback: if LLM fails, return candidates sorted by rating with template explanations
- Log prompt hash and token usage (no PII in logs)

### 3.8 Output Formatter

**Responsibility:** Merge LLM output with canonical restaurant records.

**Per recommendation:**

| Field | Source |
|-------|--------|
| Restaurant Name | Store |
| Cuisine | Store |
| Rating | Store |
| Estimated Cost | Store |
| AI-generated explanation | LLM |
| Rank | LLM order |

Validate every `restaurant_id` from the LLM exists in the candidate set; drop or flag hallucinated ids. Accept **canonical URL** matches when the LLM omits `?context=…` query params (map back to stored candidate id). **Dedupe** final recommendations by canonical URL / name so the same venue never appears twice in output.

---

## 4. End-to-End Data Flow

```mermaid
sequenceDiagram
    participant U as User
    participant UI as Presentation
    participant APP as Application Layer
    participant F as Filter Module
    participant S as Restaurant Store
    participant P as Prompt Builder
    participant E as Recommendation Engine
    participant L as Groq API

    Note over S: Populated at startup by Ingestion

    U->>UI: Enter preferences
    UI->>APP: UserPreferences
    APP->>F: filter(preferences)
    F->>S: query all / scan
    S-->>F: raw rows
    F-->>APP: candidates (≤ N)
    alt no candidates
        APP-->>UI: empty state + hints
    else has candidates
        APP->>P: build_prompt(candidates, preferences)
        P-->>E: messages
        E->>L: chat completion
        L-->>E: text / JSON
        E-->>APP: parsed ranking + explanations
        APP->>APP: merge with store records
        APP-->>UI: RecommendationResponse
        UI-->>U: formatted results
    end
```

---

## 5. Canonical Data Model

### 5.1 Restaurant (internal)

```text
Restaurant
  id: string              # canonical Zomato URL (no query string)
  name: string
  location: string        # city — parsed from address (e.g. Bangalore)
  area: string | null     # neighborhood — from HF location column (e.g. Bellandur, Domlur)
  cuisine: string         # may be comma-separated
  rating: float
  cost: float             # normalized estimated cost for two
  budget_tier: enum       # low | medium | high (derived)
  url: string | null      # original URL if needed
```

**Important:** User-facing “location” in preferences maps to **area-first filtering**. Do not use address tail fragments (e.g. `"Near Sakra World Hospital"`) as filter keys or UI dropdown values.

### 5.2 UserPreferences (input)

```text
UserPreferences
  location: string        # user-entered area or city (filters via area-first matching)
  budget: low | medium | high
  cuisine: string
  min_rating: float
  additional_preferences: string | null
  top_k: int              # default 5
```

### 5.3 Recommendation (output)

```text
Recommendation
  rank: int
  restaurant_id: string
  name: string
  cuisine: string
  rating: float
  estimated_cost: float
  explanation: string

RecommendationResponse
  recommendations: Recommendation[]
  summary: string | null
  metadata: { candidate_count, filters_applied, model }
```

---

## 6. Suggested Project Structure

```text
zomato/
├── frontend/                   # Next.js TasteFinder UI (primary)
│   └── src/app, src/components, src/lib
├── docs/
├── examples/
│   └── demo_preferences.json
├── src/
│   ├── main.py                 # CLI: ingest | filter | recommend | api | ui
│   ├── api/
│   │   ├── app.py              # FastAPI factory + CORS
│   │   ├── routes.py           # GET /api/areas, POST /api/recommend, …
│   │   └── deps.py
│   ├── presentation/
│   │   └── streamlit_app.py    # legacy UI
│   └── … (ingestion, storage, filtering, llm, services)
├── tests/
├── data/                       # gitignored cache
├── .env.example
└── requirements.txt
```

---

## 7. Technology Stack (recommended)

| Layer | Option A (fast prototype) | Option B (production-oriented) |
|-------|---------------------------|--------------------------------|
| Language | Python 3.11+ | Python 3.11+ |
| Dataset | `datasets`, `pandas` | Same + parquet cache |
| API | Streamlit (legacy, in-process) | **FastAPI + Next.js** (implemented) |
| LLM | **Groq** (`llama-3.3-70b-versatile` or `llama-3.1-8b-instant` for dev) | Same; `GROQ_MODEL` configurable |
| Config | `pydantic-settings`, `.env` | Same |
| Tests | `pytest` | `pytest` + contract tests on parser |

---

## 8. Cross-Cutting Concerns

### 8.1 Configuration

| Variable | Purpose |
|----------|---------|
| `HF_DATASET_ID` | Dataset path on Hugging Face |
| `DATA_CACHE_DIR` | Local parquet/cache |
| `GROQ_API_KEY` | Groq API key ([console.groq.com](https://console.groq.com/keys)) |
| `GROQ_MODEL` | Groq model id (e.g. `llama-3.3-70b-versatile`) |
| `MAX_CANDIDATES` | Cap before LLM |
| `DEFAULT_TOP_K` | Number of recommendations shown |

### 8.2 Security

- Never commit API keys; use environment variables
- Do not log full prompts with user free-text in production without consent
- Sanitize user input length (e.g. `additional_preferences` max 500 chars)

### 8.3 Performance

| Stage | Target |
|-------|--------|
| Filter | < 100 ms on in-memory store |
| LLM | Dominant latency (1–5 s); show loading state in UI |
| Ingestion | Once per deploy or daily job |

### 8.4 Observability

- Structured logs: `request_id`, `candidate_count`, `llm_latency_ms`, `model`
- Metrics (optional): filter hit rate, empty result rate, LLM error rate

### 8.5 Testing Strategy

| Layer | Test type |
|-------|-----------|
| Preprocessor | Unit: null handling, budget tier assignment, URL canonicalization, venue dedupe |
| Filter | Unit: each constraint + area match + combined |
| Prompt builder | Snapshot: prompt contains all candidate ids |
| Parser | Unit: valid JSON, hallucinated id rejection, canonical URL id resolution |
| Engine | Integration with mocked LLM client |
| E2E | Scripted preferences → non-empty response |

---

## 9. Deployment Views

### 9.1 Local development

```text
[Developer machine]
  Next.js (:3000) → FastAPI (:8000) → RecommendationService
                                    → Restaurant Store (local parquet)
                                    → Groq API (internet)

  Legacy: Streamlit (:8501) calls RecommendationService in-process (same machine).
  CLI: python -m src.main recommend …
```

### 9.2 Single-container demo

```text
Docker image
  ├── pre-baked parquet in image OR download on first run
  ├── FastAPI/Streamlit on :8501 or :8000
  └── secrets via env vars
```

### 9.3 Future scale (out of scope for v1)

- Separate ingestion job (cron) writing to object storage
- Stateless API replicas sharing read-only DB
- Redis cache for popular city+cuisine queries

---

## 10. Mapping to Context Workflow

| Context workflow step | Architecture components |
|-----------------------|-------------------------|
| 1. Data Ingestion | `ingestion/loader`, `ingestion/preprocessor`, `storage/restaurant_store` |
| 2. User Input | `presentation/*`, `models/preferences` |
| 3. Integration Layer | `filtering/filter_service`, `llm/prompt_builder` |
| 4. Recommendation Engine | `llm/recommendation_engine`, `llm/client`, `llm/response_parser` |
| 5. Output Display | `presentation/*`, response DTO `RecommendationResponse` |

---

## 11. Risks and Mitigations

| Risk | Mitigation |
|------|------------|
| LLM invents restaurants | Strict candidate-only prompt; id validation on parse |
| Empty filter results | Threshold hints; optional “relax filters” UX |
| Vague location values in UI | Dropdown from `get_areas()`; filter on `area`, not address fragments |
| Duplicate venue rows in dataset | Canonical URL ids at ingest; dedupe by `(name, area)`; dedupe again before LLM and in output |
| LLM returns base URL without query params | Parser maps canonical URL → stored candidate id |
| Token limit exceeded | Cap candidates; truncate `raw` fields in prompt |
| Dataset schema drift | Column mapping config; ingest validation report |
| Cost of LLM calls | Cache by hash(preferences + candidate ids); use smaller model for dev |

---

## 12. Implementation Phases

Detailed tasks and acceptance criteria live in [implementation-plan.md](./implementation-plan.md).

| Phase | Name | Deliverable |
|-------|------|-------------|
| **P0** | Foundation | Repo skeleton, config, tooling |
| **P1** | Data ingestion | HF dataset loaded, cleaned, cached |
| **P2** | Models & repository | Domain models + `RestaurantStore` |
| **P3** | Filter service | Preferences → capped candidates |
| **P4** | LLM integration | Prompt, client, parser, engine |
| **P5** | Orchestrator | `recommend()` wires filter → LLM → response |
| **P6** | Presentation layer | Next.js UI + FastAPI; legacy Streamlit optional |
| **P7** | Hardening & ship | Resilience, logging, README, optional Docker/CI |

This phased plan aligns delivery with [context.md](./context.md) objectives while keeping the LLM integration grounded on filtered, structured data.
