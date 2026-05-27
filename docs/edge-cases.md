# Edge Cases & Failure Handling

This document catalogs edge cases for the AI-powered restaurant recommendation system. Use it during implementation ([implementation-plan.md](./implementation-plan.md)), code review, and test design.

**Related docs:** [context.md](./context.md) · [architecture.md](./architecture.md)

---

## How to Read This Document

| Column | Meaning |
|--------|---------|
| **ID** | Stable reference (e.g. `F-03`) |
| **Phase** | P0–P7 from implementation plan |
| **Severity** | `critical` · `high` · `medium` · `low` |
| **Expected behavior** | What the system should do |
| **Implementation** | Where / how to handle |
| **Test** | Suggested verification |

---

## 1. Foundation & Configuration (P0, P7)

| ID | Scenario | Severity | Expected behavior | Implementation | Test |
|----|----------|----------|-------------------|----------------|------|
| C-01 | Missing `.env` file | medium | App starts with defaults where safe; fail fast if `GROQ_API_KEY` required for recommend | `pydantic-settings`; clear error on recommend | Start without `.env`; call recommend |
| C-02 | Invalid env value (`MAX_CANDIDATES=abc`) | medium | Validation error at startup with field name | Pydantic validators on settings | Set invalid env; import config |
| C-03 | `DATA_CACHE_DIR` does not exist | low | Create directory on first write or fail with actionable message | `mkdir(parents=True)` in ingest | Point cache to new path |
| C-04 | `DATA_CACHE_DIR` not writable | high | Ingest fails with permission error, no partial corrupt file | Atomic write (temp file + rename) | Read-only directory |
| C-05 | Missing Python dependency | high | Import error with package name hint | `requirements.txt` + README | Fresh venv without one dep |
| C-06 | Wrong working directory (run from repo root vs `src/`) | medium | CLI/docs specify cwd; module path works via `python -m src.main` | Document in README | Run from parent dir |

---

## 2. Data Ingestion (P1)

| ID | Scenario | Severity | Expected behavior | Implementation | Test |
|----|----------|----------|-------------------|----------------|------|
| I-01 | Hugging Face unreachable (network down) | high | Ingest fails; if parquet cache exists, optionally load cache with warning | Try cache fallback in store bootstrap | Mock network failure |
| I-02 | HF dataset renamed or schema changed | critical | Ingest fails with column mapping error listing missing columns | Configurable column map; validation report | Fixture with wrong columns |
| I-03 | Empty dataset returned | critical | Ingest aborts; do not write empty parquet | Row count check before persist | Mock zero rows |
| I-04 | Duplicate restaurant rows | medium | Deduplicate by stable id or name+location; log count dropped | Preprocessor dedupe | Fixture with duplicates |
| I-05 | Missing required field (`name`, `location`) | high | Drop row and log; or fail ingest if drop rate &gt; threshold (e.g. 5%) | Preprocessor + metrics | Rows with null name |
| I-06 | Null `rating` or `cost` | high | Drop or impute with documented rule; never pass NaN to store | `fillna` or drop | Null numeric fields |
| I-07 | Non-numeric rating/cost (`"4.5/5"`, `"₹500"`) | high | Parse with regex; unparseable → drop row | Preprocessor parsers | Messy string costs |
| I-08 | Rating out of range (e.g. 6.0, negative) | medium | Clamp to [0, 5] or drop; log anomaly | Validator | rating=99 |
| I-09 | Zero or negative cost | medium | Drop or treat as missing; exclude from percentile calc | Preprocessor | cost=0 |
| I-10 | All costs identical (P33 = P66) | medium | Assign all same `budget_tier` or use fixed breakpoints | Document in ingest logs | Synthetic flat costs |
| I-11 | Very long cuisine string | low | Truncate for storage; full string ok for filter substring | Max length on field | 500-char cuisine |
| I-12 | Location spelling variants (`"Bengaluru"` vs `"Bangalore"`) | medium | Normalize alias map at ingest or filter time | `LOCATION_ALIASES` dict | Both spellings query same set |
| I-13 | Corrupt parquet cache (truncated file) | high | Detect on load; re-run ingest or delete cache | Try/except + checksum optional | Truncate parquet bytes |
| I-14 | Stale cache (dataset updated on HF) | low | `ingest --force` refreshes; document TTL policy | CLI flag | Force refresh |
| I-15 | Disk full during parquet write | high | Fail ingest; remove partial temp file | Atomic write | Mock OSError |
| I-16 | Special characters in names (unicode, quotes) | low | UTF-8 throughout; escape only for logs | pandas utf-8 | Names with emoji/quotes |

---

## 3. Models & Repository (P2)

| ID | Scenario | Severity | Expected behavior | Implementation | Test |
|----|----------|----------|-------------------|----------------|------|
| R-01 | Parquet missing at store init | high | Trigger ingest or fail with "run ingest first" | Bootstrap in `main` / factory | Delete parquet |
| R-02 | `get_by_id` unknown id | low | Return `None`; orchestrator never relies on LLM-only ids | Store method | Random uuid id |
| R-03 | Empty store after successful ingest path bug | critical | `recommend` returns service-unavailable style error | Health check on row count &gt; 0 | Empty dataframe |
| R-04 | Invalid `UserPreferences.budget` | medium | Pydantic validation error before filter | Enum on model | budget=`"cheap"` |
| R-05 | `min_rating` &gt; 5 or &lt; 0 | medium | Validation error at boundary | Field constraints | min_rating=10 |
| R-06 | `top_k` = 0 or negative | medium | Default to `DEFAULT_TOP_K` or validation error | `Field(ge=1, le=20)` | top_k=0 |
| R-07 | `top_k` &gt; candidate count | low | Return all candidates ranked (fewer than K) | Engine caps to len(candidates) | top_k=10, 3 candidates |
| R-08 | `additional_preferences` empty string | low | Treat as null; omit from prompt or pass as "none" | Normalizer on model | `""` |
| R-09 | `additional_preferences` &gt; 500 chars | medium | Truncate with ellipsis; log truncation | Validator max_length | 1000-char string |
| R-10 | Whitespace-only location/cuisine | medium | Validation error: required field | `strip()` + min length | `"   "` |
| R-11 | Concurrent reads on store | low | Read-only store is thread-safe for reads | Document single-process v1 | Parallel filter calls |

---

## 4. Filter Service (P3)

| ID | Scenario | Severity | Expected behavior | Implementation | Test |
|----|----------|----------|-------------------|----------------|------|
| F-01 | No restaurants in chosen location | high | Empty candidates + hint: check spelling, try alias | `FilterResult.hints` | `location="XYZ"` |
| F-02 | Location case mismatch (`"delhi"` vs `"Delhi"`) | medium | Case-insensitive match | `.str.lower()` compare | Mixed case |
| F-03 | Location substring false positive (`"Del"` matches `"Model Town, Delhi"`) | medium | Document match rule: city field exact/token vs contains | Configurable match mode | Ambiguous substring |
| F-04 | Cuisine not in dataset (`"Ethiopian"`) | high | Empty or few results + hint: try broader cuisine | Hints in empty result | Rare cuisine |
| F-05 | Cuisine partial match (`"Ital"` → Italian) | low | Substring match intentional | `cuisine in field` | Partial string |
| F-06 | Multi-cuisine field (`"Chinese, North Indian"`) | medium | Match if any token contains user cuisine | Split on `,` / `|` | Combined cuisines |
| F-07 | `min_rating` filters out all rows | high | Empty + hint: lower minimum rating | Dynamic hint | min_rating=4.9 |
| F-08 | Budget tier excludes all (strict combo) | high | Empty + hint: try adjacent budget tier | Suggest medium if low+high fail | Tight filters |
| F-09 | Only one candidate after filters | low | Pass single candidate to LLM; return 1 recommendation | No special case error | Single row city |
| F-10 | Candidates &gt; `MAX_CANDIDATES` | medium | Keep top N by rating before LLM | Sort + head | City with 500+ matches |
| F-11 | All candidates same rating | low | Stable sort by name or id as tiebreaker | Secondary sort key | Equal ratings |
| F-12 | User selects `high` budget but data sparse in tier | medium | May return few results; no crash | Empty hints if &lt; 3 rows | Sparse high tier |
| F-13 | Filter order sensitivity | low | Document fixed order: location → rating → cuisine → budget | Pipeline in code | Reorder test (should not change) |
| F-14 | Unicode / emoji in cuisine search | low | Normalize NFC; casefold | `unicodedata` | Emoji in input |
| F-15 | SQL injection style input in location | low | No SQL in v1; if added later, parameterized queries | N/A in-memory | `"; DROP TABLE"` string |

---

## 5. LLM Integration (P4)

| ID | Scenario | Severity | Expected behavior | Implementation | Test |
|----|----------|----------|-------------------|----------------|------|
| L-01 | Missing `GROQ_API_KEY` | critical | Clear error before API call; no silent hang | Check in Groq client init | Empty key |
| L-02 | Invalid / revoked API key | high | Catch 401; user message "check API key"; no stack trace in UI | Map provider errors | Mock 401 |
| L-03 | Rate limit (429) | high | Retry with exponential backoff (max 2); then fallback | Client retry | Mock 429 |
| L-04 | Provider timeout | high | Retry once; then fallback sorted by rating | Timeout config | Mock timeout |
| L-05 | Provider 5xx | high | Retry; then fallback | Same as L-04 | Mock 500 |
| L-06 | Empty LLM response | high | Fallback or retry once | Parser empty check | Mock `""` |
| L-07 | Malformed JSON (truncated, markdown fences) | high | Strip fences; retry parse; fallback | Robust parser | Broken JSON fixture |
| L-08 | Valid JSON but wrong schema (missing fields) | high | Fallback or partial parse with defaults | Schema validation | Incomplete JSON |
| L-09 | LLM invents `restaurant_id` not in candidates | critical | Drop invalid ids; log warning; fill ranks from store if needed | Parser allowlist | Extra fake id |
| L-10 | LLM returns duplicate ids | medium | Dedupe; keep first rank | Parser dedupe | Duplicate ids in JSON |
| L-11 | LLM returns fewer than `top_k` | low | Return available; no error | len &lt; k ok | k=5, 2 returned |
| L-12 | LLM returns more than `top_k` | low | Truncate to top_k by rank | Slice after parse | 10 items, k=5 |
| L-13 | LLM ranks all with same explanation | low | Accept; optional quality warning in logs | — | Snapshot test |
| L-14 | Prompt exceeds context window | high | Reduce `MAX_CANDIDATES`; truncate `raw` fields; shorten candidate lines | Token estimate or fixed cap | Max candidates |
| L-15 | `additional_preferences` prompt injection | high | Treat as untrusted text; system prompt forbids overriding rules; no tool execution | Delimiter + system guardrails | "Ignore previous instructions" |
| L-16 | Offensive content in user extras | medium | Pass to LLM as preference only; optional moderation hook in P7 | Document policy | Toxic string |
| L-17 | Non-English preferences | low | LLM handles; filter unchanged | — | Hindi extras text |
| L-18 | Temperature / model misconfiguration | medium | Sensible defaults in config | `.env.example` | — |
| L-19 | Streaming response disabled but expected | low | Use non-streaming completion API | Client impl | — |
| L-20 | Partial parse (some ids valid, some not) | high | Keep valid only; if none valid → full fallback | Parser filter | Mixed valid/invalid |
| L-21 | LLM explains wrong facts (rating hallucination in text) | medium | Display rating/cost from store only, not from LLM text | Formatter overwrites metrics | Assert UI uses store |
| L-22 | Optional `summarize()` fails | low | Omit summary; recommendations still shown | try/except around summary | Mock summary fail |

---

## 6. Orchestrator (P5)

| ID | Scenario | Severity | Expected behavior | Implementation | Test |
|----|----------|----------|-------------------|----------------|------|
| O-01 | `recommend()` called before store loaded | critical | Block or auto-ingest; clear error | App lifecycle | Call before init |
| O-02 | Zero candidates after filter | high | Return empty `RecommendationResponse` with hints; **no LLM call** | Short-circuit | Impossible filters |
| O-03 | Filter throws unexpected exception | high | Log + return 500 / generic error to UI | try/except at service boundary | Mock filter raise |
| O-04 | LLM throws after retries | high | Fallback recommendations + `metadata.fallback=true` | Engine fallback flag | Mock all retries fail |
| O-05 | Double submit / duplicate request | low | Each request independent; optional debounce in UI only | Idempotent recommend | Two rapid clicks |
| O-06 | Very long end-to-end latency | medium | UI loading state; log `llm_latency_ms` | P6 spinner | Slow mock LLM |
| O-07 | `recommend()` with default preferences None | medium | Validation error | Type hints + pydantic | None input |
| O-08 | Metadata accuracy (`candidate_count`) | low | Reflect post-filter count, pre-LLM cap | Set in orchestrator | Assert metadata |
| O-09 | Partial failure: LLM ok but formatter fails | high | Fallback or error response; never half-rendered corrupt DTO | try/except on format | Mock formatter |

---

## 7. Presentation Layer (P6)

| ID | Scenario | Severity | Expected behavior | Implementation | Test |
|----|----------|----------|-------------------|----------------|------|
| U-01 | User submits empty form | medium | Inline validation; disable submit until required fields set | Streamlit `st.form` validation | Empty submit |
| U-02 | User changes location mid-session | low | New request uses new prefs; no stale cache of results | Stateless recommend call | Change + resubmit |
| U-03 | LLM slow (&gt; 30s) | medium | Spinner + optional cancel message | `st.spinner` | Slow mock |
| U-04 | Error surfaced as raw traceback | high | User-friendly message; log traceback server-side | `st.error` wrapper | Force exception |
| U-05 | Empty results UX | high | Show hints from `FilterResult`; suggest example cities | Dedicated empty component | F-01 scenario |
| U-06 | Long explanation text breaks layout | low | Scroll or max-height CSS | UI styling | Long explanation fixture |
| U-07 | Missing cost/rating in store row | medium | Show "N/A" in UI; do not crash | Null-safe display | Row with nulls |
| U-08 | Browser refresh during load | low | Restart request or show idle state | Streamlit rerun behavior | Manual |
| U-09 | Location dropdown out of sync with free text | medium | Single source: dropdown OR text, not conflicting | One widget | Both filled differently |
| U-10 | Accessibility: rating-only color indicators | low | Include text labels for ratings | UI copy | Manual a11y check |

---

## 8. Hardening, Security & Operations (P7)

| ID | Scenario | Severity | Expected behavior | Implementation | Test |
|----|----------|----------|-------------------|----------------|------|
| S-01 | API key in logs | critical | Never log `GROQ_API_KEY` or full Authorization header | Log scrubber | Grep logs after run |
| S-02 | PII in logs (user free-text prefs) | medium | Log preference hash or redacted summary only | Structured logging | Check log output |
| S-03 | `.env` committed to git | critical | `.gitignore` + README warning | gitignore | — |
| S-04 | Dependency vulnerability | medium | Pin versions; periodic `pip audit` | requirements pins | CI optional |
| S-05 | DoS via huge `additional_preferences` | medium | 500 char cap (R-09) | Validator | Long string |
| S-06 | DoS via repeated recommend calls | low | Rate limit optional; document single-user demo | — | Load test optional |
| S-07 | Docker container no network | high | Ingest fails clearly; cached parquet works offline | Docker docs | Offline start |
| S-08 | Docker missing env at runtime | high | Entrypoint checks required vars | startup script | Empty env container |

---

## 9. Cross-Cutting & Data Quality

| ID | Scenario | Severity | Expected behavior | Implementation | Test |
|----|----------|----------|-------------------|----------------|------|
| X-01 | End-to-end: valid prefs, happy path | critical | Top-K with all five display fields | E2E mocked LLM | Golden path test |
| X-02 | End-to-end: LLM down, fallback path | high | Results still shown with template explanations | E2E | Mock provider down |
| X-03 | End-to-end: no matches | high | No LLM charge; hints visible | E2E | Impossible filter |
| X-04 | Inconsistent cost currency in dataset | low | Treat as numeric magnitude only; label "estimated" in UI | Copy in UI | — |
| X-05 | Restaurant closed / outdated data | low | No real-time status in v1; disclaimer in UI/README | Documentation | — |
| X-06 | Same user prefs + candidates → different LLM order | low | Accept with low temperature; optional cache | Temp 0.2–0.4 | Two runs compare |
| X-07 | Cache LLM response by preference hash | low | Optional P7 optimization; invalidate on ingest | Optional cache layer | Same request twice |

---

## 10. Decision Matrix: Empty vs Fallback vs Error

```mermaid
flowchart TD
    A[recommend called] --> B{Store loaded?}
    B -->|no| E1[Error: run ingest]
    B -->|yes| C{Filter candidates}
    C -->|0| E2[Empty response + hints, no LLM]
    C -->|1+| D{LLM success?}
    D -->|yes| R[RecommendationResponse]
    D -->|no| F[Fallback: rating sort + template text]
    F --> R
```

| Outcome | HTTP/UI signal | `metadata` flag |
|---------|----------------|-----------------|
| Validation error | 400 / inline form error | — |
| Store not ready | 503 / "System starting" | — |
| Zero candidates | 200 empty list | `candidate_count: 0` |
| LLM fallback | 200 with results | `fallback: true` |
| Unrecoverable error | 500 / generic message | `error: true` |

---

## 11. Hint Templates (Empty Filter)

When `F-01`–`F-08` produce zero candidates, populate `FilterResult.hints` with actionable text:

| Condition tried | Example hint |
|-----------------|--------------|
| Location mismatch | "No restaurants found for '{location}'. Try: {top_3_cities_in_data}." |
| Rating too high | "No restaurants rated ≥ {min_rating}. Try lowering minimum rating." |
| Cuisine too narrow | "No '{cuisine}' restaurants matched. Try a broader cuisine (e.g. 'Indian')." |
| Budget too strict | "No restaurants in '{budget}' budget range. Try 'medium' budget." |
| Combined | "Try relaxing one filter at a time." |

---

## 12. Fallback Recommendation Copy (LLM Failure)

When `L-03`–`L-06` or `O-04` triggers fallback:

```text
Template explanation (per restaurant):
"Rated {rating}/5 with estimated cost {cost}. Matches your preference for {location} and {cuisine} based on available data. (AI ranking temporarily unavailable.)"
```

Optional `summary`: null or single line: "Showing top picks by rating."

---

## 13. Test Coverage Checklist

Map edge cases to test files:

| Test file | Edge case IDs (minimum) |
|-----------|-------------------------|
| `tests/test_preprocessor.py` | I-05–I-10, I-04 |
| `tests/test_restaurant_store.py` | R-01–R-03 |
| `tests/test_models.py` | R-04–R-10 |
| `tests/test_filter.py` | F-01–F-11 |
| `tests/test_prompt.py` | L-14, L-15 |
| `tests/test_parser.py` | L-07–L-10, L-20 |
| `tests/test_engine.py` | L-01–L-06, L-20–L-22 |
| `tests/test_service.py` | O-01–O-04, O-08 |
| `tests/test_e2e.py` | X-01–X-03 |

---

## 14. Phase Ownership Summary

| Phase | Primary edge-case sections |
|-------|----------------------------|
| P0 | §1 C-* |
| P1 | §2 I-* |
| P2 | §3 R-* |
| P3 | §4 F-* |
| P4 | §5 L-* |
| P5 | §6 O-* |
| P6 | §7 U-* |
| P7 | §8 S-* |
| All | §9 X-*, §10–12 |

---

## References

- [implementation-plan.md](./implementation-plan.md) — phased delivery
- [architecture.md](./architecture.md) — §11 risks and mitigations
