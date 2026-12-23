# HIREWISE — Recruitment Analytics Warehouse

**Live demo:** https://hirewise-qrmtrsrrbielqtvugkqyju.streamlit.app

SQL-first recruitment warehouse: normalized schema, numbered migrations,
constraints, indexes, seeded scale data, and an analytics layer answering
real hiring questions — funnel, time-to-hire, cohorts, source effectiveness,
skill supply/demand, window-function rankings. Served three ways from the
same SQL: Streamlit dashboard, FastAPI service, and `results/results.json`.

**Data is synthetic** (seeded generator, seed 42): 250,000 candidates,
2,000 companies, 25,000 jobs, 1,250,000 applications, 366,377 interviews,
43,422 offers, 1,248,810 candidate-skill rows. Findings below describe the
seeded data, not a real company.

## Architecture
```mermaid
flowchart LR
  G[Seeded generator<br/>src/seed.py] --> M[Migrations<br/>sql/migrations/001-003]
  M --> W[(Warehouse<br/>DuckDB local / PostgreSQL 16)]
  W --> A[Analytics SQL<br/>sql/analytics/01-10]
  W --> V[Mart views<br/>mart_funnel, mart_job_pipeline]
  A --> D[Streamlit dashboard<br/>app.py]
  A --> F[FastAPI service<br/>api.py]
  W --> T[Constraint / quality / API tests<br/>tests/]
```

## Schema
`companies, recruiters, candidates, skills, jobs, applications, interviews,
offers, candidate_skills, job_skills` — PK/FK/check constraints, unique
(candidate, job) application, salary band checks, stage/source enums,
indexes on pipeline foreign keys and dates.

## Run (DuckDB, default)
```bash
python -m venv .venv && .venv/bin/pip install -r requirements-full.txt
.venv/bin/python -m src.rebuild          # idempotent full seed, ~1-2 min
.venv/bin/python -m pytest tests -q     # 11 tests
.venv/bin/streamlit run app.py          # dashboard
.venv/bin/uvicorn api:app --reload      # API on :8000, docs at /docs
```
Streamlit Community Cloud / fresh clone: the dashboard seeds a light demo
sample (5,000 candidates / 500 jobs / 25,000 applications) into `/tmp` on
first load, labelled as a demo sample in the page banner — full warehouse
scale is 250,000 / 25,000 / 1,250,000. `requirements.txt` is the light
Cloud install (duckdb/pandas/streamlit only); API/Postgres/tests use
`requirements-full.txt`. `HIREWISE_DEMO_LIGHT=1` forces demo mode locally.
`python -m src.rebuild` builds the full warehouse (unchanged).

## Run (PostgreSQL 16)
Same migrations and analytics SQL, bulk-loaded via `COPY`. Local:
```bash
docker compose up -d db
docker compose --profile load run --rm loader
```
Hosted free tier (Neon) click-by-click steps: `sql/postgres/README.md`.
Any Postgres works the same way:
`DATABASE_URL=postgresql://user:pass@host/db python -m src.rebuild`.

## API
| Endpoint | Returns |
|---|---|
| `GET /health` | status, database, row counts |
| `GET /funnel` | totals, hire rate, active-stage funnel, all stages |
| `GET /time-to-hire` | median / p90 days by department |
| `GET /skill-gap` | skill supply per job, scarcest first |
| `GET /source-effectiveness` | applications, hires, hire rate by source |

Every endpoint executes the corresponding file in `sql/analytics/` against
the warehouse marts — no duplicated query logic in Python.

## Headline findings (synthetic seeded data, full scale)
- Funnel: 1,250,000 applications → 27,229 hires (2.18%); biggest active pool sits at screened (149,774).
- Source quality: Referral hire rate 3.70% vs Job Board 1.41% — referrals convert 2.6x better; LinkedIn brings the most hires (9,778) on the most applications (475,225).
- Time-to-hire: median 38 days in every department, p90 52 days.
- Offer acceptance: 82.5–83.9% by department.
- Repeat applicants: 7+ applications → 16.2% ever hired vs 2.0% for single-application candidates.
- Skill supply is broadly balanced in seeded data; scarcest is AWS at ~6.5 qualified candidates per job requiring it.
- Cohort hire rate is flat at 2.16–2.27% across 2025 months — no cohort drift in the generator.

![Hiring funnel](docs/img/funnel.png)
![Source effectiveness](docs/img/source_effectiveness.png)
![Monthly cohorts](docs/img/cohort.png)

Charts regenerate from the seeded warehouse with `python -m src.charts`.

## Analytics showcase
`sql/analytics/` — 01 funnel conversion, 02 time-to-hire percentiles,
03 monthly cohorts, 04 source effectiveness, 05 skill gap,
06 RANK() candidates per job, 07 rolling 7-day volume + LAG,
08 repeat applicants, 09 offer acceptance, 10 Pareto cumulative share.

## CI
`.github/workflows/ci.yml` runs the test suite plus a PostgreSQL 16 job
that loads the demo seed into a real Postgres service and checks counts —
proving the portable SQL on both engines.

## Limitations
Synthetic data with built-in source-quality effects (referral boost is in
the generator, so source findings demonstrate the queries, not real hiring);
stage is current state only, no event-history table yet; the API reads the
DuckDB warehouse (point it at a rebuilt file via `HIREWISE_DB`).
