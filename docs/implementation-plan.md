# Phase-Wise Implementation Plan

This plan turns [context.md](./context.md) requirements and [architecture.md](./architecture.md) design into ordered, shippable phases. Each phase has a single concern, clear deliverables, acceptance criteria, and tests before moving on.

---

## Overview


| Phase  | Name                | Primary context step                     | Exit criterion                              |
| ------ | ------------------- | ---------------------------------------- | ------------------------------------------- |
| **P0** | Foundation          | —                                        | Repo, config skeleton, tooling ready        |
| **P1** | Data ingestion      | 1. Data Ingestion                        | HF dataset loaded, cleaned, cached          |
| **P2** | Models & repository | 1. Data Ingestion (store)                | Canonical models + `RestaurantStore`        |
| **P3** | Filter service      | 3. Integration Layer (filter)            | Preferences → capped candidates, no LLM     |
| **P4** | LLM integration     | 3–4. Integration + Recommendation Engine | Ranked results + explanations from API      |
| **P5** | Orchestrator        | Application layer                        | `recommend()` wires filter → LLM → response |
| **P6** | Presentation layer  | 2 + 5. User Input + Output Display       | UI/CLI shows full recommendation flow       |
| **P7** | Hardening & ship    | Cross-cutting                            | Resilient, documented, demo-ready           |


```mermaid
flowchart LR
    P0[P0 Foundation] --> P1[P1 Ingestion]
    P1 --> P2[P2 Models & Store]
    P2 --> P3[P3 Filter]
    P3 --> P4[P4 LLM]
    P4 --> P5[P5 Orchestrator]
    P5 --> P6[P6 Presentation]
    P6 --> P7[P7 Ship]
```



**Principles:**

- Do not ingest until P0 scaffolding exists.
- Do not filter until P2 store is queryable.
- Do not call the LLM until P3 returns a reliable candidate set.
- Do not build UI until P5 orchestrator returns a stable `RecommendationResponse`.

---

## Phase P0: Foundation

**Maps to:** Architecture §6 (project structure), §8.1 (config baseline)

### Goal

Bootstrap the repository, dependencies, and baseline configuration so later phases plug into a consistent layout.

### Tasks


| #   | Task                                                                   | Output                                                                     |
| --- | ---------------------------------------------------------------------- | -------------------------------------------------------------------------- |
| 0.1 | Create project skeleton per architecture §6                            | `src/`, `tests/`, `data/`, `requirements.txt`                              |
| 0.2 | Add package layout: `src/__init__.py`, empty module dirs               | `ingestion/`, `models/`, `storage/`, `filtering/`, `llm/`, `presentation/` |
| 0.3 | Baseline `config.py` with paths and env placeholders                   | `HF_DATASET_ID`, `DATA_CACHE_DIR`                                          |
| 0.4 | Add `.gitignore` (`data/`, `.env`, `__pycache__`, `.pytest_cache`)     | Root                                                                       |
| 0.5 | Add `.env.example` (keys filled in later phases)                       | Root                                                                       |
| 0.6 | Configure `pytest`; add `tests/conftest.py` if needed                  | `tests/`                                                                   |
| 0.7 | Stub `src/main.py` with CLI entry (`ingest`, `recommend` placeholders) | Entry point                                                                |


### Dependencies (Python)

```
pandas
pydantic
pydantic-settings
python-dotenv
pytest
```

(Add `datasets` in P1.)

### Acceptance criteria

- `pip install -r requirements.txt` succeeds
- `pytest` runs (even with zero or placeholder tests)
- `python -m src.main --help` or equivalent runs without import errors
- `data/` directory exists and is gitignored

---

## Phase P1: Data Ingestion

**Maps to:** Context §1 Data Ingestion · Architecture §3.3

### Goal

Load and preprocess the [Zomato Hugging Face dataset](https://huggingface.co/datasets/ManikaSaini/zomato-restaurant-recommendation) into a normalized, cacheable form.

### Tasks


| #   | Task                                                                    | Output                          |
| --- | ----------------------------------------------------------------------- | ------------------------------- |
| 1.1 | Add `datasets` to requirements                                          | `requirements.txt`              |
| 1.2 | Implement Hugging Face loader                                           | `src/ingestion/loader.py`       |
| 1.3 | Map raw columns → `id`, `name`, `location` (city), `area`, `cuisine`, `rating`, `cost` | Column mapping in preprocessor |
| 1.4 | Preprocess: null handling, string normalization, numeric parsing        | `src/ingestion/preprocessor.py` |
| 1.5 | Compute cost percentiles; assign `budget_tier` (low / medium / high)    | In preprocessor                 |
| 1.6 | Canonicalize `id` from Zomato URL (strip `?context=…`); dedupe venues   | `src/utils/restaurant_id.py`    |
| 1.7 | Persist cache to `data/restaurants.parquet`                             | Faster restarts                 |
| 1.8 | CLI: `python -m src.main ingest` prints row count + sample rows         | Verifiable ingest               |


### Acceptance criteria

- Dataset downloads (or loads from cache) without manual edits
- Parquet cache written and reloadable on second run
- `rating` and `cost` are numeric; bad rows logged and dropped or fixed
- `budget_tier` populated for all exported rows
- **`area`** populated from HF `location` column; **`location`** is city from address
- **`id`** is canonical URL without query params; duplicate venues removed (same URL or same `name`+`area`)
- Unit tests: preprocessor null handling, budget tier boundaries, URL canonicalization, dedupe

### Tests


| File                         | Covers                    |
| ---------------------------- | ------------------------- |
| `tests/test_preprocessor.py` | Cleaning, tier assignment |


### Risks


| Risk                          | Action                                         |
| ----------------------------- | ---------------------------------------------- |
| Unexpected column names on HF | Inspect schema on first load; document mapping |
| Large download                | Document cache path in README (P7)             |
| Duplicate rows per venue      | Canonical URL + `(name, area)` dedupe at ingest |


---

## Phase P2: Models & Repository

**Maps to:** Context §1 (structured store) · Architecture §3.4, §5.1, §5.2

### Goal

Define domain models and a read-only restaurant store over ingested data.

### Tasks


| #   | Task                                                                   | Output                            |
| --- | ---------------------------------------------------------------------- | --------------------------------- |
| 2.1 | Define `Restaurant` model                                              | `src/models/restaurant.py`        |
| 2.2 | Define `UserPreferences` model (validation rules)                      | `src/models/preferences.py`       |
| 2.3 | Define `Recommendation` and `RecommendationResponse` DTOs              | `src/models/recommendation.py`    |
| 2.4 | Define `FilterResult` (`candidates`, `hints`)                          | `src/models/filter_result.py`     |
| 2.5 | Implement `RestaurantStore`: load from parquet, `get_all`, `get_by_id` | `src/storage/restaurant_store.py` |
| 2.6 | Expose store metadata: distinct **areas**, cities, cost thresholds (P33/P66) | `get_areas()`, `get_locations()` |
| 2.7 | Wire ingest CLI to build store after parquet write                     | `main.py ingest`                  |


### Acceptance criteria

- Every stored row has non-empty `id`, `name`, `location`, `area`
- Store returns ≥ 1 restaurant for a spot-check area (e.g. Bellandur) or city (Bangalore)
- `get_areas()` returns neighborhood names suitable for UI dropdowns (no address fragments)
- `get_by_id` returns correct row or `None`
- `UserPreferences` rejects invalid budget enum and out-of-range ratings
- Unit tests: store load, count, lookup by id

### Tests


| File                             | Covers                 |
| -------------------------------- | ---------------------- |
| `tests/test_restaurant_store.py` | Load, count, lookup    |
| `tests/test_models.py`           | Preferences validation |


---

## Phase P3: Filter Service

**Maps to:** Context §3 Integration Layer (filter) · Architecture §3.5

### Goal

Given `UserPreferences`, return a deterministic, capped candidate list—no LLM.

### Tasks


| #   | Task                                                                | Output                            |
| --- | ------------------------------------------------------------------- | --------------------------------- |
| 3.1 | Implement filter pipeline: area/location → min_rating → cuisine → budget → dedupe | `src/filtering/filter_service.py` |
| 3.2 | Area-first location match (exact area, city fallback, partial area substring)   | `src/utils/location.py`           |
| 3.3 | Cuisine substring match on multi-value cuisine strings              | In filter service                 |
| 3.4 | Budget filter using P33/P66 from store metadata                     | In filter service                 |
| 3.5 | Dedupe candidates by canonical URL / `(name, area)` before cap      | `src/utils/restaurant_id.py`      |
| 3.6 | Cap to `MAX_CANDIDATES` (default 30), sort by rating descending     | Config-driven                     |
| 3.7 | Empty result with hints (relax cuisine, rating, budget; suggest areas)| `FilterResult`                    |
| 3.8 | CLI helper: `get_candidates(preferences)` for manual testing        | `main.py` or filter CLI           |


### Acceptance criteria

- Bellandur (or Domlur) + Indian + low + min 3.0 returns only matching rows in that **area** (spot-check)
- `Bangalore` as location still works for city-wide search
- Impossible filter returns empty list and non-empty hints (suggest top **areas**, not address fragments)
- Candidate count never exceeds `MAX_CANDIDATES`
- No duplicate venues in candidate list (same canonical URL or same name+area)
- Filter completes in < 100 ms on in-memory store (local dev)
- Unit tests per filter dimension and combined filters

### Tests


| File                   | Covers                                  |
| ---------------------- | --------------------------------------- |
| `tests/test_filter.py` | Each constraint, cap, empty case, hints |


---

## Phase P4: LLM Integration (Groq)

**Maps to:** Context §3–4 Integration + Recommendation Engine · Architecture §3.6–3.8, §5.3

**LLM provider:** [Groq](https://groq.com/) only — **not OpenAI**.


| Setting        | Default                   | Notes                                                                        |
| -------------- | ------------------------- | ---------------------------------------------------------------------------- |
| `GROQ_API_KEY` | —                         | Required for live recommendations ([get key](https://console.groq.com/keys)) |
| `GROQ_MODEL`   | `llama-3.3-70b-versatile` | Alternative for dev: `llama-3.1-8b-instant`                                  |


### Goal

Send capped candidates to Groq; parse rankings and explanations; produce `RecommendationResponse` (without UI).

### Tasks


| #    | Task                                                                              | Output                             |
| ---- | --------------------------------------------------------------------------------- | ---------------------------------- |
| 4.1  | Extend `.env.example`: `GROQ_API_KEY`, `GROQ_MODEL`, `DEFAULT_TOP_K`              | Root                               |
| 4.2  | Implement `LLMClient` + `GroqClient` using official `groq` Python SDK             | `src/llm/client.py`                |
| 4.3  | Implement `PromptBuilder`: system + preferences + numbered candidates + JSON task | `src/llm/prompt_builder.py`        |
| 4.4  | System prompt: only listed ids; no invented restaurants                           | In prompt template                 |
| 4.5  | Implement `ResponseParser`: JSON → `{ restaurant_id, rank, explanation }`         | `src/llm/response_parser.py`       |
| 4.6  | Reject hallucinated ids; resolve canonical URL ids (strip query params)         | In parser                          |
| 4.7  | Implement `RecommendationEngine.rank_and_explain`                                 | `src/llm/recommendation_engine.py` |
| 4.8  | Merge parser output with store → `RecommendationResponse`; dedupe final output  | Formatter on engine                |
| 4.9  | Fallback on LLM failure: rating-sorted + template explanations                    | In engine                          |
| 4.10 | Optional: `summarize()` for paragraph overview                                    | In engine                          |


### Dependencies (add)

```
groq>=0.4.0
```

Use the [official Groq SDK](https://github.com/groq/groq-python) — do not add the `openai` package for this project.

### Acceptance criteria

- Prompt includes every candidate `restaurant_id` in the candidate block (with **area** and city)
- Parser handles valid JSON; graceful handling of malformed output
- Parser accepts LLM ids that match canonical URL without `?context=…`
- Each recommendation has: name, cuisine, rating, estimated_cost, explanation
- No id outside candidate set appears in output; **no duplicate venues** in top-K
- Integration test with **mocked** LLM succeeds
- One manual run against Groq API succeeds (with valid `GROQ_API_KEY`)

### Tests


| File                   | Covers                                |
| ---------------------- | ------------------------------------- |
| `tests/test_prompt.py` | Ids present, preferences embedded     |
| `tests/test_parser.py` | Valid JSON, bad JSON, hallucinated id |
| `tests/test_engine.py` | Mock client end-to-end                |


---

## Phase P5: Orchestrator

**Maps to:** Architecture §3.2 (application layer)

### Goal

Single service method that runs the full backend pipeline: validate → filter → LLM → response.

### Tasks


| #   | Task                                                                           | Output                                                           |
| --- | ------------------------------------------------------------------------------ | ---------------------------------------------------------------- |
| 5.1 | Implement `RecommendationService.recommend(preferences)`                       | `src/api/service.py` or `src/services/recommendation_service.py` |
| 5.2 | Wire: validate → filter → empty short-circuit (hints only) → engine → response | Same module                                                      |
| 5.3 | Load/store singleton at startup (ingest if cache missing)                      | `main.py` or app factory                                         |
| 5.4 | Attach metadata: `candidate_count`, `filters_applied`, `model`                 | `RecommendationResponse`                                         |
| 5.5 | CLI: `python -m src.main recommend --location ...`                             | Scriptable demo                                                  |


### Acceptance criteria

- `recommend()` returns `RecommendationResponse` without UI
- Empty filter returns structured empty response with hints, no LLM call
- Second CLI call reuses loaded store (no re-ingest)
- Unit tests with mocked filter + mocked LLM
- Integration test: real store + mocked LLM → valid response shape

### Tests


| File                    | Covers                             |
| ----------------------- | ---------------------------------- |
| `tests/test_service.py` | Orchestration, empty filter, mocks |
| `tests/test_e2e.py`     | Full pipeline, mocked LLM          |


---

## Phase P6: Presentation Layer

**Maps to:** Context §2 User Input, §5 Output Display · Architecture §3.1

### Goal

Collect preferences and display recommendations via **Next.js + FastAPI** (primary). Legacy Streamlit remains for reference.

### Tasks


| #   | Task                                                                         | Output                              |
| --- | ---------------------------------------------------------------------------- | ----------------------------------- |
| 6.1 | FastAPI: `POST /api/recommend`, `GET /api/areas`, `GET /api/metadata`        | `src/api/routes.py`, `src/api/app.py` |
| 6.2 | Next.js TasteFinder UI (Culinaria / Stitch design tokens)                    | `frontend/`                         |
| 6.3 | Form: **area**, budget, cuisine, min rating, additional preferences          | `frontend/src/components/SearchForm.tsx` |
| 6.4 | Results cards — name, cuisine, rating, cost, AI explanation                  | `frontend/src/components/RecommendationCard.tsx` |
| 6.5 | Loading, empty state, fallback banner                                        | `frontend/src/components/*`         |
| 6.6 | Area dropdown from `GET /api/areas`                                          | UX                                  |
| 6.7 | Optional: toggle for LLM summary paragraph                                     | Search form checkbox                |
| 6.8 | (Legacy) Streamlit app                                                       | `src/presentation/streamlit_app.py` |


### Acceptance criteria

- User can submit all preference fields from context §2 (area/location, budget, cuisine, rating, extras)
- User sees top-K with all five output fields from context §5
- Area dropdown shows proper neighborhoods (e.g. Bellandur, HSR) — not vague address strings
- Empty filter shows helpful message, not a stack trace
- App survives refresh / second submit without crash
- Results contain no duplicate restaurants

---

## Phase P7: Hardening & Ship

**Maps to:** Architecture §8–9, §11

### Goal

Production-demo quality: resilience, observability, documentation, optional containerization.

### Tasks


| #   | Task                                                                  | Output                                     |
| --- | --------------------------------------------------------------------- | ------------------------------------------ |
| 7.1 | Finalize `pydantic-settings` for all env vars                         | `src/config.py`                            |
| 7.2 | LLM timeout + retry with backoff (max 2 retries)                      | `src/llm/client.py`                        |
| 7.3 | Truncate `additional_preferences` to 500 chars                        | Model validation                           |
| 7.4 | Structured logging: `request_id`, `candidate_count`, `llm_latency_ms` | Logging config                             |
| 7.5 | Never log API keys or full prompts by default                         | Code review                                |
| 7.6 | Pin or range `requirements.txt`                                       | Reproducible installs                      |
| 7.7 | README: prerequisites, install, ingest, run UI, env vars              | `README.md`                                |
| 7.8 | Sample demo preferences                                               | `examples/demo_preferences.json`           |
| 7.9 | Optional: Dockerfile + CI (`pytest` on push)                          | `Dockerfile`, `.github/workflows/test.yml` |


### Acceptance criteria

- New developer can run ingest + UI in < 15 minutes via README
- LLM outage triggers fallback, not crash
- Invalid input returns clear validation message
- `pytest` passes locally
- All context workflow steps are demo-able end-to-end

---

## Traceability Matrix


| Context requirement                                   | Phase(s)                    |
| ----------------------------------------------------- | --------------------------- |
| Load HF Zomato dataset                                | P1                          |
| Extract name, location (city), **area**, cuisine, cost, rating | P1                          |
| Canonical venue ids + dedupe at ingest                       | P1                          |
| Canonical data in store                                      | P2                          |
| Collect area/location, budget, cuisine, min rating, extras | P2 (model), P6 (UI)         |
| Filter by area (not address fragments)                       | P3                          |
| Dedupe candidates and recommendations                        | P3, P4                      |
| Pass structured data to LLM prompt                    | P4                          |
| Prompt for reasoning and ranking                      | P4                          |
| LLM ranks restaurants                                 | P4                          |
| LLM explains each pick                                | P4                          |
| Optional summarize choices                            | P4 (engine), P6 (UI toggle) |
| Wire full backend pipeline                            | P5                          |
| Display name, cuisine, rating, cost, explanation      | P4 (DTO), P6 (UI)           |
| Resilience, config, docs                              | P7                          |


---

## Suggested Timeline (indicative)


| Phase | Focus               | Rough effort |
| ----- | ------------------- | ------------ |
| P0    | Foundation          | 0.5 day      |
| P1    | Data ingestion      | 1 day        |
| P2    | Models & repository | 0.5–1 day    |
| P3    | Filter service      | 1 day        |
| P4    | LLM integration     | 1–2 days     |
| P5    | Orchestrator        | 0.5 day      |
| P6    | Presentation        | 1 day        |
| P7    | Hardening & ship    | 1 day        |


**Total:** ~6–8 days for a solo developer familiar with Python and LLM APIs.

---

## Definition of Done (whole project)

Aligned with [context.md](./context.md) objectives:

1. Application accepts user preferences (location, budget, cuisine, rating, extras).
2. Recommendations use the real Hugging Face Zomato dataset.
3. LLM produces personalized rankings and explanations grounded in filtered data.
4. Results are displayed clearly with all required fields; **no duplicate venues**.
5. Automated tests cover store, filter, prompt, parser, orchestration (mocked LLM).
6. README documents end-to-end setup and run.
7. After code changes affecting ingest, run `python -m src.main ingest --force` to refresh parquet.

---

## Quick Start Checklist (execute in order)

```text
[ ] P0  skeleton, config, pytest, .gitignore
[ ] P1  loader, preprocessor, parquet cache, canonical ids + dedupe, ingest CLI
[ ] P2  models, RestaurantStore (get_areas), tests
[ ] P3  filter_service (area-first) + dedupe + tests
[ ] P4  Groq client, prompt, parser (canonical URL), engine + dedupe + tests
[ ] P5  RecommendationService.recommend + CLI
[x] P6  Next.js UI + FastAPI (legacy Streamlit optional)
[ ] P7  retries, logging, README, demo script, optional Docker/CI
```

---

## References

- [context.md](./context.md) — problem statement and workflow
- [architecture.md](./architecture.md) — components, data models, risks

