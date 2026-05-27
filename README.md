# TasteFinder — AI Restaurant Recommendations

AI-powered restaurant discovery using the [Zomato Hugging Face dataset](https://huggingface.co/datasets/ManikaSaini/zomato-restaurant-recommendation). Filter by area, budget, and cuisine; Groq ranks matches and explains each pick.

## Stack

| Layer | Technology |
|-------|------------|
| Backend | Python 3.11+, FastAPI, Pydantic |
| Frontend | **Next.js 15** (recommended UI) |
| Data | Parquet cache, in-memory store |
| LLM | Groq (`llama-3.3-70b-versatile`) |
| Legacy UI | Streamlit (`python -m src.main ui`) — deprecated |

## Prerequisites

- Python 3.11+
- Node.js 20+ and npm (for the web UI)
- [Groq API key](https://console.groq.com/keys)

## Quick start

### 1. Python backend

```bash
cd "d:\Cursor Files\zomato"
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS/Linux

pip install -r requirements.txt
copy .env.example .env          # add GROQ_API_KEY
python -m src.main ingest --force
python -m src.main api
```

API runs at **http://localhost:8000** — docs at `/docs`.

### 2. Next.js frontend

In a second terminal:

```bash
cd frontend
copy .env.local.example .env.local
npm install
npm run dev
```

Open **http://localhost:3000**.

## CLI (no UI)

```bash
python -m src.main recommend \
  --location BTM \
  --budget medium \
  --cuisine Italian \
  --min-rating 3.5 \
  --top-k 5
```

## Environment variables

| Variable | Purpose |
|----------|---------|
| `GROQ_API_KEY` | Groq API key (required for AI ranking) |
| `GROQ_MODEL` | Model id (default: `llama-3.3-70b-versatile`) |
| `DATA_CACHE_DIR` | Cache directory (default: `data`) |
| `API_PORT` | FastAPI port (default: `8000`) |
| `CORS_ORIGINS` | Comma-separated origins for Next.js (default: `http://localhost:3000`) |

Frontend (`frontend/.env.local`):

| Variable | Purpose |
|----------|---------|
| `NEXT_PUBLIC_API_URL` | Backend URL (default: `http://localhost:8000`) |

## API endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/api/health` | Health check |
| `GET` | `/api/metadata` | Restaurant and area counts |
| `GET` | `/api/areas` | Neighborhood list for dropdown |
| `POST` | `/api/recommend` | Body: `UserPreferences` → `RecommendationResponse` |

## Project layout

```text
zomato/
├── frontend/              # Next.js TasteFinder UI (primary)
├── src/
│   ├── api/               # FastAPI routes
│   ├── services/          # RecommendationService
│   ├── presentation/      # Legacy Streamlit app
│   └── ...
├── docs/                  # Architecture, implementation plan
├── data/                  # Parquet cache (gitignored)
└── tests/
```

Card photos are **cuisine-themed stock placeholders** (Unsplash) — the Hugging Face dataset does not include venue images.

## Tests

```bash
set PYTHONPATH=.
pytest
```

## After re-ingest

Run `python -m src.main ingest --force`, then **restart the API** so the in-memory store reloads.

## Deploy (Railway + Vercel)

See [deploymentplan.md](deploymentplan.md) and copy variables from [railway.env.example](railway.env.example).

After Railway deploy, verify:

- `https://<railway-url>/api/ready` → `"data_loaded": true`
- Vercel `NEXT_PUBLIC_API_URL` points to Railway
- Railway `CORS_ORIGINS` includes your Vercel URL

## Docs

- [architecture.md](docs/architecture.md)
- [implementation-plan.md](docs/implementation-plan.md)
- [issues.md](docs/issues.md)
