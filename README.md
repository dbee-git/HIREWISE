# HIREWISE — Recruitment Analytics Warehouse

SQL-first recruitment warehouse: normalized schema, numbered migrations,
constraints, indexes, seeded scale data, and an analytics layer answering
real hiring questions — funnel, time-to-hire, cohorts, source effectiveness,
skill supply/demand, window-function rankings.

**Data is synthetic** (seeded generator, seed 42): 50,000 candidates,
800 companies, 5,000 jobs, 250,000 applications, 73,668 interviews,
8,769 offers. Findings below describe the seeded data, not a real company.

## Architecture
```mermaid
flowchart LR
  G[Seeded generator<br/>src/seed.py] --> M[Migrations<br/>sql/migrations/001-003]
  M --> W[(DuckDB warehouse<br/>PostgreSQL-compatible SQL)]
  W --> A[Analytics SQL<br/>sql/analytics/01-10]
  W --> V[Mart views<br/>mart_funnel, mart_job_pipeline]
  A --> D[Streamlit dashboard<br/>app.py]
  W --> T[Constraint / quality tests<br/>tests/]
```

## Schema
`companies, recruiters, candidates, skills, jobs, applications, interviews,
offers, candidate_skills, job_skills` — PK/FK/check constraints, unique
(candidate, job) application, salary band checks, stage/source enums,
indexes on pipeline foreign keys and dates.

## Run
```bash
python -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python -m src.rebuild          # idempotent, ~10s
.venv/bin/python -m pytest tests -q     # 6 tests
.venv/bin/streamlit run app.py
```
PostgreSQL: migrations use portable SQL; see `sql/postgres/README.md`.

## Headline findings (synthetic seeded data)
- Funnel: 250,000 applications → 5,412 hires (2.2%); biggest active pool sits at screened (30,092).
- Source quality: Referral hire rate 3.59% vs Job Board 1.37% — referrals convert 2.6x better despite fewer applications.
- Time-to-hire: median 38-39 days across departments, p90 ~52 days.
- Offer acceptance: 80.8-84.5% by department.
- Repeat applicants: 7+ applications → 16.5% ever hired vs 2.6% for single-application candidates.
- Skill supply is broadly balanced (~6.5 qualified candidates per job per skill) in seeded data.

## Analytics showcase
`sql/analytics/` — 01 funnel conversion, 02 time-to-hire percentiles,
03 monthly cohorts, 04 source effectiveness, 05 skill gap,
06 RANK() candidates per job, 07 rolling 7-day volume + LAG,
08 repeat applicants, 09 offer acceptance, 10 Pareto cumulative share.

## Limitations
Synthetic data with built-in source-quality effects; DuckDB demo engine
(PostgreSQL-compatible SQL, production notes included); stage is current
state only, no event-history table yet.
