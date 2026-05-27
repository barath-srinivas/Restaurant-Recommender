# Deployment Plan (Railway + Vercel)

This plan deploys:
- **Backend (FastAPI)** on **Railway**
- **Frontend (Next.js)** on **Vercel**

---

## 1) Pre-deploy Checklist

- Code pushed to GitHub repository
- `.env` is **not** committed (keep secrets in platform env vars)
- You have a valid `GROQ_API_KEY`
- Backend builds locally with:
  - `pip install -r requirements.txt`
  - `python -m src.main ingest --force`
  - `python -m src.main api --host 0.0.0.0 --port 8000`
- Frontend builds locally with:
  - `cd frontend && npm install && npm run build`

---

## 2) Deploy Backend on Railway

### 2.1 Create Railway service

1. Go to [Railway](https://railway.app/) and create a new project.
2. Choose **Deploy from GitHub repo** and select this repository.
3. Set **Root Directory** to repository root (not `frontend`).

### 2.2 Configure service commands

- **Build Command**
  - `pip install -r requirements.txt`
- **Start Command** (from `railway.json`)
  - `bash scripts/railway_start.sh`

The start script copies **`deploy/restaurants.parquet`** into `data/` when present (recommended for hobby Railway plans). Otherwise it runs ingest (needs ~1–2 GB RAM; small plans often OOM with `Killed`).

> Copy variables from `railway.env.example` into Railway.

### 2.3 Add Railway environment variables

Set these in Railway service variables:

- `GROQ_API_KEY=<your key>`
- `GROQ_MODEL=llama-3.3-70b-versatile`
- `HF_DATASET_ID=ManikaSaini/zomato-restaurant-recommendation`
- `DATA_CACHE_DIR=data`
- `RESTAURANTS_PARQUET=restaurants.parquet`
- `MAX_CANDIDATES=30`
- `DEFAULT_TOP_K=5`
- `LLM_TEMPERATURE=0.3`
- `LLM_TIMEOUT_SECONDS=60`
- `API_HOST=0.0.0.0`
- `API_PORT=8000`
- `CORS_ORIGINS=https://<your-vercel-domain>`
- `CORS_ORIGIN_REGEX=https://.*\.vercel\.app`
- `AUTO_INGEST_IF_MISSING=true`

For preview deployments, append preview origins:
- `CORS_ORIGINS=https://<your-vercel-domain>,https://*.vercel.app`

### 2.4 Data ingestion on Railway

Railway disks are **ephemeral** unless you add a volume. Choose one:

**Option A (recommended):** ship `deploy/restaurants.parquet` in the repo (already in git). Startup copies it in seconds — no Hugging Face download on Railway.

**Option B:** set `AUTO_INGEST_IF_MISSING=true` only on plans with **≥2 GB RAM** (ingest may still fail on hobby tier with `Killed`).

**Option C:** run manually in Railway shell:

`python -m src.main ingest --force`

Then restart the service.

Check readiness: `GET /api/ready` should return `"data_loaded": true`.

### 2.5 Verify backend

Use your Railway public URL:

- `GET https://<railway-backend-url>/api/health` -> `{"status":"ok"}`
- `GET https://<railway-backend-url>/api/metadata`
- `GET https://<railway-backend-url>/docs`

---

## 3) Deploy Frontend on Vercel

### 3.1 Create Vercel project

1. Go to [Vercel](https://vercel.com/) and import the same GitHub repository.
2. Set **Root Directory** to `frontend`.
3. Framework should auto-detect as **Next.js**.

### 3.2 Configure environment variables in Vercel

- `NEXT_PUBLIC_API_URL=https://<railway-backend-url>` (required — used by Next.js rewrites to proxy `/api/*`; **redeploy Vercel after setting**)

### 3.3 Build settings (usually auto-detected)

- Install: `npm install`
- Build: `npm run build`
- Output: default Next.js

### 3.4 Verify frontend

- Open `https://<your-vercel-domain>`
- Submit a recommendation request
- Confirm browser network calls hit:
  - `https://<railway-backend-url>/api/areas`
  - `https://<railway-backend-url>/api/recommend`

---

## 4) Production CORS Finalization

Once Vercel domain is stable:

1. Update Railway `CORS_ORIGINS` to exact domains:
   - `https://<your-vercel-domain>`
   - (optional) `https://<your-custom-domain>`
2. Remove temporary wildcard origins if not needed.
3. Redeploy Railway.

---

## 5) Operational Runbook

### Re-ingest dataset

1. Run on Railway: `python -m src.main ingest --force`
2. Restart backend service

### Rotate Groq key

1. Update `GROQ_API_KEY` in Railway
2. Redeploy backend

### Smoke test after each deploy

- Backend `/api/health` returns `ok`
- Frontend home loads
- One recommendation request succeeds end-to-end

---

## 6) Common Failure Fixes

- **422/500 from API on recommend**
  - Check Railway logs for validation or Groq errors
- **Frontend can’t reach backend**
  - Verify `NEXT_PUBLIC_API_URL` is correct and uses `https`
- **CORS blocked in browser**
  - Add exact Vercel domain to Railway `CORS_ORIGINS`
- **No data / empty responses after deploy**
  - Run ingest on Railway and restart service

---

## 7) Final Go-live Checklist

- [ ] Railway backend URL is stable and healthy
- [ ] Vercel frontend points to Railway URL
- [ ] CORS configured to only required domains
- [ ] Groq key set in Railway env vars
- [ ] Ingestion completed on Railway
- [ ] One full recommendation flow tested in production

