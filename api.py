"""HIREWISE FastAPI service over the DuckDB warehouse marts/analytics.

Run:  uvicorn api:app --reload          (after: python -m src.rebuild)
DB path: $HIREWISE_DB, default ./hirewise.duckdb next to this file.
Data is synthetic (seeded generator); see README.
"""
import os, pathlib
from decimal import Decimal

import duckdb
from fastapi import FastAPI, HTTPException

ROOT = pathlib.Path(__file__).resolve().parent
app = FastAPI(title="HIREWISE API", version="1.0",
              description="Recruitment analytics over a synthetic seeded warehouse.")


def db_path():
    return pathlib.Path(os.environ.get("HIREWISE_DB", ROOT / "hirewise.duckdb"))


def _clean(v):
    if isinstance(v, Decimal):
        return float(v)
    if hasattr(v, "isoformat"):
        return v.isoformat()
    return v


def query(sql):
    p = db_path()
    if not p.exists():
        raise HTTPException(503, "warehouse not built; run: python -m src.rebuild")
    con = duckdb.connect(str(p), read_only=True)
    try:
        cur = con.execute(sql)
        cols = [d[0] for d in cur.description]
        return [{c: _clean(v) for c, v in zip(cols, row)} for row in cur.fetchall()]
    finally:
        con.close()


def analytics(name):
    sql = "\n".join(l for l in (ROOT / "sql/analytics" / name).read_text().splitlines()
                    if not l.strip().startswith("--"))
    return query(sql)


@app.get("/health")
def health():
    p = db_path()
    if not p.exists():
        return {"status": "degraded", "database": p.name, "db_exists": False,
                "hint": "run: python -m src.rebuild"}
    counts = query("""SELECT (SELECT COUNT(*) FROM candidates) AS candidates,
                             (SELECT COUNT(*) FROM jobs) AS jobs,
                             (SELECT COUNT(*) FROM applications) AS applications""")[0]
    return {"status": "ok", "database": p.name, "db_exists": True, "counts": counts,
            "data": "synthetic (seeded generator, seed 42)"}


@app.get("/funnel")
def funnel():
    stages = analytics("01_funnel_conversion.sql")
    totals = query("""SELECT COUNT(*) AS total_applications,
                             SUM(CASE WHEN stage='hired' THEN 1 ELSE 0 END) AS hires
                      FROM applications""")[0]
    totals["hire_rate_pct"] = round(100.0 * totals["hires"] / totals["total_applications"], 2)
    return {**totals, "active_stages": stages,
            "all_stages": query("SELECT stage, applications FROM mart_funnel "
                                "ORDER BY applications DESC")}


@app.get("/time-to-hire")
def time_to_hire():
    return {"by_department": analytics("02_time_to_hire.sql")}


@app.get("/skill-gap")
def skill_gap():
    return {"skills_scarcest_first": analytics("05_skill_gap.sql")}


@app.get("/source-effectiveness")
def source_effectiveness():
    return {"by_source": analytics("04_source_effectiveness.sql")}
