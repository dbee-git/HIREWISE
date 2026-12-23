"""Idempotent rebuild: migrations + seed + analytics results. CLI: python -m src.rebuild [--db path] [--small]"""
import argparse, json, pathlib
import duckdb
from src.seed import generate

ROOT=pathlib.Path(__file__).resolve().parent.parent
TABLES=["companies","candidates","skills","jobs","recruiters","applications",
        "interviews","offers","candidate_skills","job_skills"]

def rebuild(db_path="hirewise.duckdb", small=False):
    p=pathlib.Path(db_path)
    if p.exists(): p.unlink()
    con=duckdb.connect(str(p))
    for f in sorted((ROOT/"sql/migrations").glob("*.sql")):
        con.execute(f.read_text())
    data=generate(n_candidates=2000,n_companies=100,n_jobs=400,n_applications=8000) if small else generate()
    # jobs inserted without recruiter first? recruiter col added in 002; insert recruiters before jobs FK check is off in duckdb by default order: companies, recruiters, candidates, skills, jobs...
    order=["companies","recruiters","candidates","skills","jobs","candidate_skills",
           "job_skills","applications","interviews","offers"]
    import pandas as pd
    for t in order:
        df=pd.DataFrame(data[t])
        con.register("tmp_df",df)
        con.execute(f"INSERT INTO {t} SELECT * FROM tmp_df")
        con.unregister("tmp_df")
    counts={t:con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in TABLES}
    results={}
    for f in sorted((ROOT/"sql/analytics").glob("*.sql")):
        sql=chr(10).join(l for l in f.read_text().splitlines() if not l.strip().startswith("--"))
        cur=con.execute(sql); cols=[d[0] for d in cur.description]
        results[f.stem]=[dict(zip(cols,[str(v) for v in row])) for row in cur.fetchall()[:25]]
    if not small:
        out=ROOT/"results"; out.mkdir(exist_ok=True)
        (out/"results.json").write_text(json.dumps({"counts":counts,"analytics":results},indent=1,default=str))
    con.close(); return counts

if __name__=="__main__":
    ap=argparse.ArgumentParser(); ap.add_argument("--db",default="hirewise.duckdb")
    ap.add_argument("--small",action="store_true"); a=ap.parse_args()
    print(rebuild(a.db,a.small))
