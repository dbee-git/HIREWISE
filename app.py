"""HIREWISE Streamlit dashboard over DuckDB marts. Synthetic seeded data.

Fresh clone / Streamlit Community Cloud: if hirewise.duckdb is missing, the
app seeds a smaller demo warehouse (2,000 candidates / 8,000 applications)
on first load so the deployed page works with zero setup. For the full
250k-candidate / 1.25M-application warehouse run: python -m src.rebuild
"""
import pathlib

import duckdb
import streamlit as st

ROOT = pathlib.Path(__file__).parent
DB = ROOT / "hirewise.duckdb"

st.set_page_config(page_title="HIREWISE", layout="wide")
st.title("HIREWISE — Recruitment Analytics")

if not DB.exists():
    with st.spinner("First load: seeding demo warehouse (2k candidates, 8k applications)…"):
        from src.rebuild import rebuild
        rebuild(str(DB), small=True)

con = duckdb.connect(str(DB), read_only=True)


def q(sql):
    return con.execute(sql).df()


def analytics(name):
    sql = "\n".join(l for l in (ROOT / "sql/analytics" / name).read_text().splitlines()
                    if not l.strip().startswith("--"))
    return q(sql)


n_candidates = q("SELECT COUNT(*) n FROM candidates").n[0]
n_applications = q("SELECT COUNT(*) n FROM applications").n[0]
demo = " Demo-scale seed — full warehouse: `python -m src.rebuild`." if n_candidates < 250_000 else ""
st.caption(f"Synthetic seeded warehouse ({n_candidates:,} candidates, "
           f"{n_applications:,} applications). SQL-first: every chart is a "
           f"query in sql/analytics/.{demo}")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Candidates", f"{n_candidates:,}")
c2.metric("Applications", f"{n_applications:,}")
hires = q("SELECT COUNT(*) n FROM applications WHERE stage='hired'").n[0]
c3.metric("Hires", f"{hires:,}")
c4.metric("Jobs", f"{q('SELECT COUNT(*) n FROM jobs').n[0]:,}")

st.subheader("Hiring funnel")
st.bar_chart(q("SELECT stage, applications FROM mart_funnel").set_index("stage"))
st.subheader("Source effectiveness")
st.dataframe(analytics("04_source_effectiveness.sql"))
st.subheader("Skill demand vs supply (scarcest first)")
st.dataframe(analytics("05_skill_gap.sql"))
st.subheader("Cohort by application month")
st.line_chart(analytics("03_cohort_by_month.sql")
              .set_index("cohort_month")[["applications", "reached_interview"]])
