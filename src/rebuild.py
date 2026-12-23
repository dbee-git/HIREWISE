"""Idempotent rebuild: migrations + seed + analytics results.

DuckDB (default, local demo):
    python -m src.rebuild [--db path] [--small]

PostgreSQL (Neon / docker-compose / any Postgres 14+):
    DATABASE_URL=postgresql://user:pass@host/db python -m src.rebuild
    python -m src.rebuild --database-url postgresql://... [--small]

The same migrations and analytics SQL run on both engines. The PostgreSQL
path bulk-loads with COPY; the DuckDB path registers pandas frames.
"""
import argparse, json, os, pathlib

from src.seed import generate

ROOT = pathlib.Path(__file__).resolve().parent.parent
TABLES = ["companies", "candidates", "skills", "jobs", "recruiters", "applications",
          "interviews", "offers", "candidate_skills", "job_skills"]
# Insert order respects foreign keys on both engines.
ORDER = ["companies", "recruiters", "candidates", "skills", "jobs", "candidate_skills",
         "job_skills", "applications", "interviews", "offers"]


DEMO_SCALE = dict(n_candidates=5000, n_companies=200, n_jobs=500,
                  n_applications=25000)  # light Streamlit Cloud demo sample


def _data(small):
    if small:  # demo sample only; full warehouse scale is generate() defaults
        return generate(**DEMO_SCALE)
    return generate()  # 250k candidates / 25k jobs / 1.25M applications


def _analytics(query):
    """Run every sql/analytics/*.sql via query(sql) -> (cols, rows)."""
    results = {}
    for f in sorted((ROOT / "sql/analytics").glob("*.sql")):
        sql = "\n".join(l for l in f.read_text().splitlines()
                        if not l.strip().startswith("--"))
        cols, rows = query(sql)
        results[f.stem] = [dict(zip(cols, [str(v) for v in row])) for row in rows[:25]]
    return results


def _write_results(counts, results, small):
    if small:
        return
    out = ROOT / "results"; out.mkdir(exist_ok=True)
    (out / "results.json").write_text(
        json.dumps({"counts": counts, "analytics": results}, indent=1, default=str))


def rebuild_duckdb(db_path="hirewise.duckdb", small=False):
    import duckdb, pandas as pd
    p = pathlib.Path(db_path)
    if p.exists():
        p.unlink()
    con = duckdb.connect(str(p))
    for f in sorted((ROOT / "sql/migrations").glob("*.sql")):
        con.execute(f.read_text())
    data = _data(small)
    for t in ORDER:
        con.register("tmp_df", pd.DataFrame(data[t]))
        con.execute(f"INSERT INTO {t} SELECT * FROM tmp_df")
        con.unregister("tmp_df")
    counts = {t: con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in TABLES}

    def query(sql):
        cur = con.execute(sql)
        return [d[0] for d in cur.description], cur.fetchall()

    if not small:
        _write_results(counts, _analytics(query), small)
    con.close()
    return counts


def _copy_value(v):
    if v is None:
        return "\\N"
    if isinstance(v, bool):
        return "true" if v else "false"
    return str(v).replace("\\", "\\\\").replace("\t", " ").replace("\n", " ")


def rebuild_postgres(database_url, small=False):
    import psycopg  # optional dependency, only needed for this path
    data = _data(small)
    with psycopg.connect(database_url) as con:
        with con.cursor() as cur:
            # Idempotent: drop prior warehouse objects, then re-run migrations.
            cur.execute("DROP VIEW IF EXISTS mart_job_pipeline, mart_funnel CASCADE")
            cur.execute("DROP TABLE IF EXISTS " + ", ".join(reversed(ORDER)) + " CASCADE")
            for f in sorted((ROOT / "sql/migrations").glob("*.sql")):
                cur.execute(f.read_text())
            for t in ORDER:
                with cur.copy(f"COPY {t} FROM STDIN") as copy:
                    lines = []
                    for row in data[t]:
                        lines.append("\t".join(_copy_value(v) for v in row))
                        if len(lines) >= 10000:
                            copy.write(("\n".join(lines) + "\n").encode())
                            lines.clear()
                    if lines:
                        copy.write(("\n".join(lines) + "\n").encode())
            counts = {}
            for t in TABLES:
                cur.execute(f"SELECT COUNT(*) FROM {t}")
                counts[t] = cur.fetchone()[0]

            def query(sql):
                cur.execute(sql)
                return [d.name for d in cur.description], cur.fetchall()

            if not small:
                _write_results(counts, _analytics(query), small)
        con.commit()
    return counts


def rebuild(db_path="hirewise.duckdb", small=False, database_url=None):
    if database_url:
        return rebuild_postgres(database_url, small=small)
    return rebuild_duckdb(db_path, small=small)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default="hirewise.duckdb")
    ap.add_argument("--small", action="store_true", help="light demo sample (5k candidates / 500 jobs / 25k applications)")
    ap.add_argument("--database-url", default=os.environ.get("DATABASE_URL"),
                    help="PostgreSQL URL; defaults to $DATABASE_URL. "
                         "Unset = local DuckDB file.")
    a = ap.parse_args()
    print(rebuild(a.db, a.small, database_url=a.database_url))
