# Issues Tracker

Living log of bugs, gaps, and follow-ups for the Zomato recommendation project.

**Related docs:** [implementation-plan.md](./implementation-plan.md) · [edge-cases.md](./edge-cases.md) · [architecture.md](./architecture.md)

**Last updated:** 2026-05-24

---

## Summary

| Status | Count |
|--------|------:|
| Resolved | 8 |
| Open — high | 2 |
| Open — medium | 7 |
| Open — low / future | 5 |
| Known limitation (v1) | 6 |

---

## How to use this file

| Column | Meaning |
|--------|---------|
| **ID** | Stable reference (`ISS-###`) |
| **Severity** | `critical` · `high` · `medium` · `low` |
| **Phase** | P0–P7 from [implementation-plan.md](./implementation-plan.md) |
| **Edge case** | Cross-ref to [edge-cases.md](./edge-cases.md) when applicable |

When closing an issue, move it to **Resolved** with date and fix reference (commit, PR, or file path).

---

## Resolved

| ID | Title | Severity | Phase | Resolved | Fix |
|----|-------|----------|-------|----------|-----|
| ISS-001 | Location dropdown showed vague address fragments (e.g. `"Near Sakra World Hospital"`) | high | P6 | 2026-05-24 | UI uses `store.get_areas()`; filter matches `area` first via `src/utils/location.py` |
| ISS-002 | Same restaurant appeared multiple times in recommendations | high | P1, P3, P4 | 2026-05-24 | Canonical URL ids at ingest; dedupe in filter, engine, parser, and output (`src/utils/restaurant_id.py`) |
| ISS-003 | LLM returned base Zomato URL without `?context=…`; parser dropped valid picks | high | P4 | 2026-05-24 | `ResponseParser` resolves canonical URL → stored candidate id |
| ISS-004 | Area searches (e.g. Bellandur) often returned zero results while city field matched poorly | high | P3 | 2026-05-24 | Area-first location matching; city fallback for `"Bangalore"` |
| ISS-005 | Duplicate rows in parquet (~41k rows, many same venue) | medium | P1 | 2026-05-24 | Ingest dedupes by canonical URL + `(name, area)`; re-ingest → ~9k unique venues |
| ISS-302 | No REST API (FastAPI) | low | P6 | 2026-05-24 | `src/api/` — `GET /api/areas`, `POST /api/recommend`, etc. |
| ISS-206 | No demo preferences file | medium | P7 | 2026-05-24 | `examples/demo_preferences.json` |

**Note:** After re-ingest, restart the API (`python -m src.main api`) or legacy Streamlit so the cached store reloads.

---

## Open — high

| ID | Title | Severity | Phase | Edge case | Description | Suggested fix |
|----|-------|----------|-------|-----------|-------------|---------------|
| ISS-101 | README could expand Docker/CI sections | medium | P7 | — | Root `README.md` added with ingest, API, and Next.js quick start | Extend with Docker/CI when P7.9 lands |
| ISS-102 | LLM sometimes returns `restaurant_id: null` | high | P4 | L-08, L-20 | Observed in manual testing logs; valid JSON but missing ids → fewer recommendations than `top_k` | Strengthen prompt; parser retry or backfill ranks from remaining candidates |
| ISS-103 | API / Streamlit store cache stale after re-ingest | high | P6 | U-02 | `@lru_cache` on FastAPI deps and `@st.cache_resource` on Streamlit keep old parquet until process restart | Document restart in README; optional cache bust on ingest |

---

## Open — medium

| ID | Title | Severity | Phase | Edge case | Description | Suggested fix |
|----|-------|----------|-------|-----------|-------------|---------------|
| ISS-201 | Phase P7 hardening incomplete | medium | P7 | — | Checklist items 7.1–7.9 largely open (see [Quick Start Checklist](./implementation-plan.md#quick-start-checklist)) | Complete P7 tasks per implementation plan |
| ISS-202 | No structured logging (`request_id`, `llm_latency_ms`) | medium | P7 | — | Basic logging exists; no request correlation or LLM latency metrics | Add structured logging config (P7.4) |
| ISS-203 | Filter performance test flaky on full store | medium | P3 | — | `test_filter_under_100ms_on_full_store` can exceed 100 ms (~115 ms observed) | Relax threshold, mark `@pytest.mark.slow`, or optimize city-wide `Bangalore` scan |
| ISS-204 | Area substring match may false-positive | medium | P3 | F-03 | Query `"Road"` could match many areas (Bannerghatta Road, etc.) | Prefer exact area match for dropdown; substring only for custom input ≥ N chars |
| ISS-205 | Empty-filter hints reference cities, not areas | medium | P3 | F-01 | Hints say “Try areas like: …” but edge-case doc template still mentions cities | Align copy in `FilterService` and [edge-cases.md §11](./edge-cases.md#11-hint-templates-empty-filter) |
| ISS-207 | ~20% of raw HF rows dropped at ingest | medium | P1 | I-05, I-06, I-07 | Unparseable ratings (`NEW`) and costs; within `max_drop_rate` but reduces coverage | Document in README; optional softer rating rules for `NEW` venues |
| ISS-208 | `additional_preferences` max length not enforced in Streamlit | medium | P6 | R-09, S-05 | Model allows 500 chars; UI `text_area` has `max_chars` but CLI does not truncate | Add shared validator truncation (P7.3) |

---

## Open — low / future

| ID | Title | Severity | Phase | Edge case | Description | Suggested fix |
|----|-------|----------|-------|-----------|-------------|---------------|
| ISS-301 | No Dockerfile or CI workflow | low | P7 | S-04 | P7.9 optional items not implemented | Add `Dockerfile` + `.github/workflows/test.yml` |
| ISS-303 | No LLM response cache | low | P7 | X-07 | Repeated identical requests re-call Groq | Optional hash-based cache (P7) |
| ISS-304 | No HF download fallback when offline | low | P1 | I-01 | Ingest fails if HF unreachable and no parquet | Bootstrap load-from-cache with warning |
| ISS-305 | No atomic parquet write verification in all paths | low | P1 | I-13, C-04 | `write_parquet_atomic` exists; corrupt-cache UX could be clearer | Actionable error + “delete cache and re-ingest” message |
| ISS-306 | Accessibility: rating display | low | P6 | U-10 | Metrics rely on numbers only | Add explicit text labels for screen readers |
| ISS-307 | Implementation plan checklist unchecked | low | — | — | Quick Start Checklist still `[ ]` for P0–P7 | Mark completed phases after review |

---

## Known limitations (v1 by design)

| ID | Topic | Notes |
|----|-------|-------|
| LIM-01 | Dataset geography | Zomato HF data is predominantly **Bangalore**; other cities have sparse coverage |
| LIM-02 | No user accounts | Stateless demo; no saved preferences or history |
| LIM-03 | No live Zomato API | Static parquet cache only; restaurant status may be outdated ([X-05](./edge-cases.md)) |
| LIM-04 | Single-process app | Streamlit runs filter + LLM in-process; no separate backend service |
| LIM-05 | Cost currency | Numeric magnitude only; UI labels “estimated cost for two” without currency enforcement |
| LIM-06 | LLM explanation quality | Rankings grounded on candidates; explanation text may still hallucinate details ([L-21](./edge-cases.md)) — UI must always show rating/cost from store |

---

## Test coverage gaps

Issues from [edge-cases.md §13](./edge-cases.md#13-test-coverage-checklist) not yet fully covered by automated tests:

| Edge case IDs | Area | Priority |
|---------------|------|----------|
| I-01, I-02, I-13 | Ingestion network / schema / corrupt cache | medium |
| L-03, L-04, L-05 | Groq retry on 429/5xx/timeout | medium — client has retry logic; needs dedicated tests |
| U-04 | UI shows user-friendly error, not traceback | medium — manual |
| S-01, S-02 | API keys and PII not in logs | high before production |
| X-02 | E2E fallback when LLM down | medium |

**Current test status:** 78 tests passing (`pytest`).

---

## Phase completion snapshot

| Phase | Status | Notes |
|-------|--------|-------|
| P0 Foundation | Done | Skeleton, config, pytest, CLI |
| P1 Data ingestion | Done | Includes canonical URL + dedupe (ISS-005) |
| P2 Models & store | Done | `get_areas()`, `get_locations()` |
| P3 Filter service | Done | Area-first + dedupe; perf test flaky (ISS-203) |
| P4 LLM integration | Done | Groq client, retry; null id issue open (ISS-102) |
| P5 Orchestrator | Done | `RecommendationService.recommend` |
| P6 Presentation | Done | Streamlit UI; cache stale issue (ISS-103) |
| P7 Hardening & ship | **Not started** | README, logging, demo file, CI (ISS-201) |

---

## References

- [context.md](./context.md) — requirements
- [architecture.md](./architecture.md) — design and risk mitigations
- [edge-cases.md](./edge-cases.md) — full edge-case catalog (C-*, I-*, F-*, L-*, etc.)
