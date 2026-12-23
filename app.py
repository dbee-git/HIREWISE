"""HIREWISE Streamlit dashboard over DuckDB marts. Synthetic seeded data.

Streamlit Community Cloud / fresh clone: seeds a light demo sample
(5,000 candidates / 500 jobs / 25,000 applications) into /tmp on first load.
That is a demo sample only — the full warehouse is 250,000 candidates /
25,000 jobs / 1,250,000 applications, built with: python -m src.rebuild

Set HIREWISE_DEMO_LIGHT=1 to force the light demo even if a full local
hirewise.duckdb exists. Set HIREWISE_DEMO_LIGHT=0 to use the local full DB.
"""
import os
import pathlib
import tempfile
import threading

import duckdb
import streamlit as st

ROOT = pathlib.Path(__file__).parent
FULL_DB = ROOT / "hirewise.duckdb"
DEMO_DB = pathlib.Path(tempfile.gettempdir()) / "hirewise_demo.duckdb"
DEMO_CANDIDATES = 5_000
DEMO_JOBS = 500
DEMO_APPLICATIONS = 25_000
FULL_LABEL = "250,000 candidates / 25,000 jobs / 1,250,000 applications"
_lock = threading.Lock()


def _truthy(value):
    return str(value).strip().lower() in {"1", "true", "yes", "on"}


def _demo_light():
    env = os.environ.get("HIREWISE_DEMO_LIGHT")
    if env is not None:
        return _truthy(env)
    # Streamlit Community Cloud markers (best-effort; missing full DB below
    # also defaults to demo, so a fresh Cloud clone is light either way).
    if any(os.environ.get(k) for k in
           ("STREAMLIT_SHARING_MODE", "STREAMLIT_CLOUD", "STREAMLIT_RUNTIME_ENV")):
        return True
    return not FULL_DB.exists()


def _valid_demo(path):
    try:
        con = duckdb.connect(str(path), read_only=True)
        try:
            counts = con.execute(
                "SELECT (SELECT COUNT(*) FROM candidates),"
                " (SELECT COUNT(*) FROM jobs),"
                " (SELECT COUNT(*) FROM applications)").fetchone()
        finally:
            con.close()
        return counts == (DEMO_CANDIDATES, DEMO_JOBS, DEMO_APPLICATIONS)
    except Exception:
        return False


@st.cache_resource(show_spinner="First load: seeding light demo sample "
                   "(5k candidates, 500 jobs, 25k applications)…")
def ensure_demo_db():
    """Build demo DB atomically in /tmp; safe under concurrent first loads."""
    with _lock:
        if DEMO_DB.exists() and _valid_demo(DEMO_DB):
            return str(DEMO_DB)
        from src.rebuild import rebuild
        tmp = DEMO_DB.with_suffix(f".{os.getpid()}.tmp.duckdb")
        try:
            rebuild(str(tmp), small=True)
            os.replace(tmp, DEMO_DB)  # atomic; never expose a half-built DB
        finally:
            tmp.unlink(missing_ok=True)
            pathlib.Path(str(tmp) + ".wal").unlink(missing_ok=True)
        return str(DEMO_DB)


st.set_page_config(page_title="HIREWISE", layout="wide")
st.title("HIREWISE — Recruitment Analytics")

demo = _demo_light()
try:
    db_path = ensure_demo_db() if demo else str(FULL_DB)
    con = duckdb.connect(db_path, read_only=True)
except Exception as exc:  # show a readable error instead of a blank crash
    st.error(f"Could not open the HIREWISE warehouse: {exc}")
    st.stop()


def q(sql):
    return con.execute(sql).df()


def analytics(name):
    sql = "\n".join(l for l in (ROOT / "sql/analytics" / name).read_text().splitlines()
                    if not l.strip().startswith("--"))
    return q(sql)


try:
    n_candidates = int(q("SELECT COUNT(*) n FROM candidates").n[0])
    n_jobs = int(q("SELECT COUNT(*) n FROM jobs").n[0])
    n_applications = int(q("SELECT COUNT(*) n FROM applications").n[0])
    hires = int(q("SELECT COUNT(*) n FROM applications WHERE stage='hired'").n[0])
    funnel = q("SELECT stage, applications FROM mart_funnel").set_index("stage")
    source = analytics("04_source_effectiveness.sql")
    skill_gap = analytics("05_skill_gap.sql")
    cohort = analytics("03_cohort_by_month.sql") \
        .set_index("cohort_month")[["applications", "reached_interview"]]
finally:
    con.close()

if demo:
    st.info(f"Demo sample (synthetic): {n_candidates:,} candidates, "
            f"{n_jobs:,} jobs, {n_applications:,} applications — light seed "
            f"for Streamlit Cloud free tier. Full warehouse scale: {FULL_LABEL} "
            f"(`python -m src.rebuild`).")
else:
    st.caption(f"Synthetic seeded warehouse ({n_candidates:,} candidates, "
               f"{n_jobs:,} jobs, {n_applications:,} applications). "
               f"SQL-first: every chart is a query in sql/analytics/.")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Candidates", f"{n_candidates:,}")
c2.metric("Applications", f"{n_applications:,}")
c3.metric("Hires", f"{hires:,}")
c4.metric("Jobs", f"{n_jobs:,}")

st.subheader("Hiring funnel")
st.bar_chart(funnel)
st.subheader("Source effectiveness")
st.dataframe(source)
st.subheader("Skill demand vs supply (scarcest first)")
st.dataframe(skill_gap)
st.subheader("Cohort by application month")
st.line_chart(cohort)
