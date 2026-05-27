# Google Stitch UI Design Prompt

Copy everything below the line into Google Stitch.

---

## Prompt (copy from here)

Design a modern, polished **web app UI** for an **AI-powered restaurant recommendation product** inspired by **Zomato**. This is a consumer-facing discovery experience: users enter dining preferences, the backend filters a real restaurant dataset, and an LLM ranks results with personalized explanations.

### Product summary

**Name (working):** Zomato AI Recommendations  
**Tagline:** “Find your next favorite spot — filtered by data, ranked by AI.”  
**Platform:** Responsive web app (desktop-first, mobile-friendly). Single-page flow with clear sections.  
**Audience:** Urban diners in India (primarily Bangalore) choosing where to eat based on area, budget, cuisine, and rating.

**What it is NOT (do not design):** user login/signup, cart, checkout, delivery tracking, live map, restaurant owner dashboard, or payment flows.

---

### User journey (design all states)

1. **Landing / search** — User sees hero + preference form.
2. **Loading** — User submitted preferences; AI is ranking (~2–5 seconds). Show progress, not a blank screen.
3. **Results** — Top K restaurant cards with AI explanations.
4. **Empty results** — No restaurants matched filters; show helpful hints (not an error page).
5. **Degraded mode** — AI unavailable; still show rating-sorted results with a subtle banner (“Showing top picks by rating”).
6. **Validation error** — Inline field errors (e.g. missing area, empty cuisine).

---

### Screen 1: Preference form (primary input)

Collect these fields — all required except where noted:

| Field | Type | Notes |
|-------|------|-------|
| **Area** | Searchable dropdown + “Other” custom text | ~92 neighborhoods: Bellandur, Domlur, HSR, Koramangala, Indiranagar, BTM, etc. **Not** vague address strings. Helper text: “Pick your neighborhood or type a city like Bangalore.” |
| **Budget** | Segmented control or pill selector | 3 options: **Low** (budget-friendly), **Medium** (moderate), **High** (premium). Show short subtitle under each tier. |
| **Cuisine** | Text input with suggestions | Placeholder: “Chinese, Italian, North Indian…” Substring match on multi-cuisine strings. |
| **Minimum rating** | Slider 0.0–5.0 (step 0.5) | Default 3.5. Show star visual alongside numeric value. |
| **Additional preferences** | Optional multiline text | Placeholder: “family-friendly, quick service, outdoor seating…” Max 500 chars. |
| **Number of results** | Slider or stepper | Range 1–20, default 5. |
| **Show AI summary** | Toggle | When on, show optional paragraph overview above results. |

**Primary CTA:** “Get recommendations” (full-width on mobile).

**Secondary info (sidebar or footer stats):**
- “9,000+ restaurants in dataset”
- “92 areas available”

---

### Screen 2: Results (primary output)

Display **ranked recommendation cards** (default top 5). Each card MUST show:

| Element | Source | Design notes |
|---------|--------|--------------|
| **Rank badge** | #1, #2, #3… | Prominent but not overwhelming |
| **Restaurant name** | Data | Headline typography |
| **Cuisine** | Data | Tag/chip style |
| **Rating** | Data | e.g. “4.3 / 5” with star icon — always from data, never LLM text |
| **Estimated cost** | Data | e.g. “₹600 for two” |
| **AI explanation** | LLM | 2–4 lines, conversational: “Why this pick” — distinct visual treatment (quote block, light AI accent, sparkle icon) |
| **Area** (optional) | Data | Small location chip e.g. “Domlur” |

**Optional AI summary block** (toggle-controlled): One info/summary card above the list — e.g. “Great North Indian options in HSR for a relaxed dinner.”

**Collapsible “Search details”** (expander): candidate count, model name, filters applied (for transparency/debug feel without cluttering main UI).

**Card layout:** Vertical stack on mobile; consider 2-column grid on desktop for cards #2–5 with #1 as a featured “hero” card.

**No duplicate restaurants** in the list — each venue appears once.

---

### Screen 3: Empty state

When filters match nothing:

- Friendly illustration or icon (empty plate / map pin)
- Headline: “No restaurants matched your filters”
- Bulleted **actionable hints**, e.g.:
  - “Try areas like: BTM, Koramangala, Indiranagar”
  - “Lower minimum rating”
  - “Try a broader cuisine (e.g. Indian)”
  - “Try medium budget instead of high”
- CTA: “Adjust filters” (scroll back to form)

No stack traces, no raw error codes.

---

### Screen 4: Loading state

During AI ranking:

- Skeleton cards OR centered spinner with copy: “Finding restaurants and generating AI recommendations…”
- Disable submit button
- Optional subtle progress animation (food/dining themed, tasteful)

---

### Visual direction & brand

**Inspiration:** Zomato, Swiggy Dineout, Google Maps restaurant lists — clean food-tech, trustworthy, appetizing but not cluttered.

**Mood:** Warm, modern, confident. Feels “smart” (AI) without being cold or overly technical.

**Color palette (suggested — adapt freely):**
- Primary: Zomato-adjacent red/coral OR sophisticated burgundy (not a direct trademark copy)
- Secondary: warm neutrals (cream, soft gray backgrounds)
- Accent: green for ratings, amber for budget tiers
- AI elements: subtle purple/blue gradient or soft glow for “AI explanation” blocks

**Typography:** Clear hierarchy — bold restaurant names, readable body for explanations, numeric tabular figures for ratings/cost.

**Components to design:**
- Header with logo/wordmark + one-line value prop
- Form section with grouped fields
- Budget tier pills (3 states: default, selected, hover)
- Star rating display + slider
- Restaurant result cards (default, hover, #1 featured variant)
- AI summary info banner
- Fallback warning banner (soft amber)
- Empty state panel
- Loading skeletons
- Inline validation errors
- Sidebar stats panel (desktop) / compact stats bar (mobile)

**Imagery:** Use placeholder food/restaurant thumbnails on cards if helpful (optional — dataset has no images; generic cuisine icons acceptable).

---

### API / data contract (for realistic content in mocks)

**Request (user preferences):**
```json
{
  "location": "Domlur",
  "budget": "low",
  "cuisine": "Indian",
  "min_rating": 3.5,
  "additional_preferences": "family-friendly",
  "top_k": 5
}
```

**Response (recommendations):**
```json
{
  "recommendations": [
    {
      "rank": 1,
      "restaurant_id": "https://www.zomato.com/bangalore/...",
      "name": "Nature's Restaurant",
      "cuisine": "North Indian, Chinese",
      "rating": 4.2,
      "estimated_cost": 450,
      "explanation": "Strong rating for Indian cuisine in Domlur within your budget, and fits your family-friendly preference."
    }
  ],
  "summary": "Top picks lean toward casual North Indian spots with solid ratings.",
  "hints": [],
  "metadata": {
    "candidate_count": 12,
    "filters_applied": { "location": "Domlur", "budget": "low", "cuisine": "Indian", "min_rating": 3.5 },
    "model": "llama-3.3-70b-versatile",
    "fallback": false
  }
}
```

Use realistic Bangalore restaurant names in mocks: Nature's Restaurant, Mainland China, Absolute Barbecues, etc.

---

### UX principles

1. **Trust:** Ratings and cost always come from structured data — visually separate from AI prose.
2. **Clarity:** One primary action per screen section; form → results flow is obvious.
3. **Forgiveness:** Empty states guide users to fix filters, not blame them.
4. **Speed perception:** Loading state during LLM call (dominant latency).
5. **Accessibility:** Text labels on ratings (not color-only), sufficient contrast, touch targets ≥ 44px on mobile.

---

### Deliverables requested from Stitch

1. **Desktop layout** (1280px) — full flow: form + results
2. **Mobile layout** (390px) — stacked form and cards
3. **Component spec** — buttons, inputs, cards, badges, banners
4. **All UI states** — default, loading, results, empty, fallback, validation error
5. **Design tokens** — colors, type scale, spacing, border radius, shadows

---

### Sample copy for mock content

**Hero headline:** “Discover restaurants picked for you”  
**Hero subtext:** “Filter thousands of real venues, then let AI rank the best matches with reasons you'll actually care about.”  
**Example explanation:** “Rated 4.5/5 with North Indian and Chinese options — great value in Domlur and matches your family-friendly request.”  
**Fallback banner:** “AI ranking temporarily unavailable — showing top picks by rating instead.”

---

## End of prompt
