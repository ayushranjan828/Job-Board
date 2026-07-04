# Job Board

A small job board: FastAPI backend, static HTML/CSS/Tailwind/JS frontend styled
like a departure board, GitHub Actions CI/CD, deployed to Vercel.

## Stack

- **Backend:** FastAPI (Python), served as a Vercel serverless function
- **Frontend:** HTML + Tailwind (CDN) + vanilla JS, served as static files
- **CI/CD:** GitHub Actions — runs tests on every push/PR, deploys to Vercel on push to `main`
- **Hosting:** Vercel

## File structure

```
job-board/
├── .github/
│   └── workflows/
│       └── ci-cd.yml        # test + deploy pipeline
├── api/
│   └── index.py             # Vercel entrypoint (exposes FastAPI `app`)
├── backend/
│   ├── __init__.py
│   ├── data.py               # seed data + in-memory store
│   ├── main.py                # FastAPI routes
│   └── models.py              # Pydantic schemas
├── css/
│   └── styles.css             # board theme + flip animation
├── js/
│   └── app.js                  # fetch, render, filter, detail panel
├── tests/
│   └── test_api.py             # pytest suite run by CI
├── index.html                   # frontend entry point
├── requirements.txt
├── vercel.json                   # rewrites /api/* to the FastAPI function
├── .gitignore
└── README.md
```

## 1. Run it locally

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Run the API
uvicorn backend.main:app --reload --port 8000
```

The frontend calls `/api/...` on the same origin, so for local full-stack
testing the easiest option is the Vercel CLI (mirrors production routing):

```bash
npm install --global vercel
vercel dev
```

Then open the printed local URL (defaults to `http://localhost:3000`).

Run the test suite:

```bash
pytest -v
```

## 2. Push the code to GitHub

```bash
cd job-board
git init
git add .
git commit -m "Initial commit: job board (FastAPI + Tailwind)"
git branch -M main
git remote add origin https://github.com/<your-username>/<your-repo>.git
git push -u origin main
```

## 3. CI/CD pipeline (GitHub Actions)

`.github/workflows/ci-cd.yml` runs on every push/PR to `main`:

1. **test job** — installs dependencies and runs `pytest`.
2. **deploy job** — only runs on a push to `main`, and only if `test` passed.
   It uses the Vercel CLI to build and deploy to production.

The deploy job needs three repository secrets (Settings → Secrets and
variables → Actions → New repository secret):

| Secret | Where to get it |
|---|---|
| `VERCEL_TOKEN` | Vercel dashboard → Account Settings → Tokens → Create |
| `VERCEL_ORG_ID` | Run `vercel link` locally once; it's written to `.vercel/project.json` |
| `VERCEL_PROJECT_ID` | Same file, `.vercel/project.json`, after `vercel link` |

To generate those two IDs:

```bash
npm install --global vercel
vercel login
vercel link        # answer the prompts, creates .vercel/project.json
cat .vercel/project.json
```

Copy `orgId` and `projectId` into the matching GitHub secrets. (`.vercel/` is
git-ignored, so this file never gets committed.)

## 4. Deploy to Vercel via the pipeline

Once the three secrets are set, any push to `main` will:

1. Run the test suite.
2. If it passes, build the project and deploy it to your Vercel production
   domain automatically — no manual `vercel deploy` needed.

You can also trigger the very first deploy manually to confirm the Vercel
project itself is set up correctly:

```bash
vercel --prod
```

After that, let the GitHub Actions pipeline handle every future deploy.

## API reference

| Method | Path | Description |
|---|---|---|
| GET | `/api/health` | Health check |
| GET | `/api/jobs` | List jobs. Query params: `search`, `location`, `job_type`, `remote_only`, `status` |
| GET | `/api/jobs/{id}` | Get a single job |
| POST | `/api/jobs` | Create a job (see `backend/models.py` for the payload shape) |

## Notes

- The API uses an in-memory data store seeded with sample postings. On
  Vercel's serverless runtime, each function instance may be recycled between
  requests, so jobs created via `POST /api/jobs` aren't guaranteed to persist.
  Swap `backend/data.py` for a real database (Postgres, etc.) before treating
  this as production-ready.
- Tailwind is loaded via CDN, so there's no frontend build step to maintain.
