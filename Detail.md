Test Automation Dashboard — Full-Stack Build Guide
A portfolio project that mirrors real Layer-1/O-RAN test automation work: ingest test run results, store them, and visualize pass/fail trends, timing data, and flaky tests through a web dashboard.

1. Project Goals
Show you can build a real full-stack app: REST API + database + auth + React frontend + deployment.
Tie the project directly to your actual domain (5G PHY test automation) so you can speak to it fluently in interviews.
Keep scope achievable in 3–5 weeks of part-time work.
Core features (MVP):

Ingest test run results (via API or file upload — JUnit XML / custom JSON).
Store test runs, individual test cases, and their pass/fail/duration history.
Dashboard: pass rate over time, average execution time, flaky test detection.
Drill-down: click a test case → see its full history across runs.
Basic auth (login) so it's not a fully open app.
Stretch features (if time allows):

Slack/email alert when a test starts flaking.
GitHub Actions/Jenkins webhook integration for live ingestion.
Compare two runs side-by-side.
2. Tech Stack
Layer	Choice	Why
Backend	FastAPI (Python)	You already know Python; async, auto-generates OpenAPI docs, fast to build
Database	PostgreSQL	Real relational DB, good for time-series-ish query patterns
ORM	SQLAlchemy + Alembic	Standard, handles migrations
Frontend	React (Vite) + TypeScript	Industry standard for full-stack roles
Charts	Recharts	Simple, good-looking React charting
Auth	JWT (FastAPI-Users or simple custom)	Enough to demonstrate auth without over-engineering
Deployment	Docker Compose locally → Railway/Render (backend+DB) + Vercel (frontend)	Free tiers, quick to deploy
CI ingestion (stretch)	GitHub Actions workflow posting JUnit XML to your API	Ties back to real CI/CD experience
If you'd rather use Node/Express instead of FastAPI, the architecture below still applies — just swap the backend layer.

3. Architecture Overview
[Test Runner / CI / Upload Script]
        │  (POST JSON or JUnit XML)
        ▼
[FastAPI Backend] ── SQLAlchemy ──▶ [PostgreSQL]
        │
        │  REST API (JSON)
        ▼
[React Frontend] ── Recharts ──▶ Dashboard UI
Backend exposes REST endpoints for ingesting and querying test data.
Frontend is a separate app (SPA) that consumes the API.
A small Python script (or GitHub Action) simulates "CI" by generating and posting fake test run data — this is what you'll use to populate the dashboard with realistic history.
4. Database Schema
users
  id (PK)
  email
  hashed_password
  created_at

test_suites
  id (PK)
  name              -- e.g. "PUSCH_Uplink_Regression"
  description
  created_at

test_runs
  id (PK)
  test_suite_id (FK -> test_suites.id)
  triggered_by       -- e.g. "jenkins", "manual", "github_actions"
  started_at
  finished_at
  status             -- "passed" | "failed" | "partial"
  git_commit_sha     -- optional, nice touch

test_cases
  id (PK)
  test_run_id (FK -> test_runs.id)
  name               -- e.g. "test_pusch_dmrs_config_3"
  status             -- "passed" | "failed" | "skipped"
  duration_ms
  error_message      -- nullable, populated on failure
  created_at
Derived/computed (via queries, not stored):

Flaky test = same test_cases.name within a suite that has both passed and failed statuses across the last N runs.
Pass rate over time = group test_runs by day/week, compute % passed.
5. API Design
POST   /auth/register
POST   /auth/login                 -> returns JWT

POST   /test-runs                  -> ingest a new test run (with nested test_cases)
GET    /test-runs                  -> list runs (filter by suite, date range, status)
GET    /test-runs/{id}             -> single run detail with all test cases

GET    /test-suites                -> list suites
GET    /test-suites/{id}/trends    -> pass rate + avg duration over time for a suite

GET    /test-cases/{name}/history  -> full history of one test case across runs (for flaky detection + drill-down)
GET    /analytics/flaky-tests      -> computed list of flaky tests, ranked by flip frequency
Example ingestion payload:

{
  "suite_name": "PUSCH_Uplink_Regression",
  "triggered_by": "github_actions",
  "git_commit_sha": "a1b2c3d",
  "test_cases": [
    { "name": "test_pusch_dmrs_config_1", "status": "passed", "duration_ms": 1240 },
    { "name": "test_pusch_dmrs_config_2", "status": "failed", "duration_ms": 980, "error_message": "Timing mismatch on symbol 4" }
  ]
}
6. Frontend Pages
Login page — simple email/password form.
Dashboard (home) — overview cards (total runs, overall pass rate, active flaky tests) + a pass-rate-over-time line chart.
Test Suites list — table of suites with latest status, click into one.
Suite detail page — pass rate trend chart + duration trend chart + list of recent runs.
Run detail page — table of all test cases in that run, filter by status, click into a failing one to see the error message.
Flaky Tests page — ranked list of tests that flip between pass/fail, with a small sparkline per test.
7. Step-by-Step Build Plan
Phase 0 — Setup (Day 1)
 Create GitHub repo (test-automation-dashboard), add .gitignore, README stub.
 Set up Docker Compose with postgres service for local dev.
 Scaffold FastAPI project (backend/) and React+Vite+TS project (frontend/).
Phase 1 — Backend Core (Days 2–5)
 Define SQLAlchemy models for all 4 tables.
 Set up Alembic migrations, run first migration.
 Build POST /test-runs ingestion endpoint (accepts nested test cases in one request).
 Build GET /test-runs and GET /test-runs/{id}.
 Write a Python seed script that generates ~60 days of fake test run history (vary pass/fail patterns so some tests look flaky). This is critical — realistic data makes the dashboard demo-able.
 Test all endpoints with FastAPI's auto-generated Swagger UI (/docs).
Phase 2 — Auth (Days 6–7)
 Add users table, register/login endpoints, JWT issuance.
 Protect write endpoints (ingestion) with auth; keep reads open or also protected — your call.
Phase 3 — Analytics Endpoints (Days 8–10)
 GET /test-suites/{id}/trends — aggregate pass rate + avg duration by day.
 GET /test-cases/{name}/history — all statuses over time for one test case.
 GET /analytics/flaky-tests — SQL query or Python logic to detect status flips per test name.
 Write a couple of unit tests for the flaky-test detection logic specifically — good interview talking point.
Phase 4 — Frontend Shell (Days 11–13)
 Set up React Router, auth context, protected routes, Axios/fetch client with JWT header.
 Build login page wired to /auth/login.
 Build basic layout (sidebar/nav + content area).
Phase 5 — Dashboard & Visualizations (Days 14–18)
 Home dashboard with summary cards + Recharts line chart for overall pass rate.
 Test suites list page.
 Suite detail page with trend charts.
 Run detail page with test case table (sortable/filterable by status).
 Flaky tests page with ranked list + sparklines.
Phase 6 — Polish (Days 19–21)
 Loading states, empty states, error handling on the frontend.
 Responsive layout pass.
 README with architecture diagram, setup instructions, screenshots/GIF of the dashboard.
Phase 7 — Deployment (Days 22–24)
 Deploy Postgres + FastAPI backend to Railway or Render.
 Deploy React frontend to Vercel, point it at the deployed API.
 Set environment variables properly (no secrets in repo).
 Smoke test the live deployment end-to-end.
Phase 8 — Stretch Goals (optional, ongoing)
 GitHub Actions workflow in a dummy repo that runs pytest and posts results to your API on every push — makes ingestion "real" instead of simulated.
 Slack webhook alert when a test starts flaking.
 Run comparison view (diff two runs).
8. How to Talk About This in Interviews
Design decisions: why Postgres over Mongo (relational data, need for aggregation queries), why JWT over sessions, why you modeled flaky detection as a query rather than a stored flag (recomputed, always fresh vs. stale cached state).
Domain tie-in: explicitly mention this mirrors your work building O-RAN/PHY test benches and CodeChecker/SAST quality pipelines at Ericsson — you're not guessing at what a test dashboard needs, you've lived it.
Scaling thought: if asked "how would this handle 10,000 test runs/day," talk about indexing test_runs.started_at, partitioning by date, and moving analytics to a scheduled aggregation job instead of computing on read.
9. Suggested Repo Structure
test-automation-dashboard/
├── backend/
│   ├── app/
│   │   ├── models.py
│   │   ├── schemas.py
│   │   ├── routers/
│   │   ├── auth.py
│   │   └── main.py
│   ├── alembic/
│   ├── seed_data.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── pages/
│   │   ├── components/
│   │   ├── api/
│   │   └── App.tsx
│   └── package.json
├── docker-compose.yml
└── README.md
Next Steps
If you want, I can generate the actual starter code for any phase above — e.g., the SQLAlchemy models + Alembic setup, the seed script that generates realistic flaky-test history, or the React dashboard components with Recharts wired up to mock data.