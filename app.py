"""HIREWISE Streamlit dashboard over DuckDB marts. Synthetic seeded data."""
import pathlib
import duckdb, pandas as pd, streamlit as st
ROOT=pathlib.Path(__file__).parent; DB=ROOT/"hirewise.duckdb"
st.set_page_config(page_title="HIREWISE",layout="wide"); st.title("HIREWISE — Recruitment Analytics")
st.caption("Synthetic seeded warehouse (50k candidates, 250k applications). SQL-first: every chart is a query in sql/analytics/.")
if not DB.exists():
    st.warning("Run: python -m src.rebuild"); st.stop()
con=duckdb.connect(str(DB),read_only=True)
def q(sql): return con.execute(sql).df()
c1,c2,c3,c4=st.columns(4)
c1.metric("Candidates",f"{q('SELECT COUNT(*) n FROM candidates').n[0]:,}")
c2.metric("Applications",f"{q('SELECT COUNT(*) n FROM applications').n[0]:,}")
hires=q("SELECT COUNT(*) n FROM applications WHERE stage='hired'").n[0]
c3.metric("Hires", f"{hires:,}")
c4.metric("Jobs",f"{q('SELECT COUNT(*) n FROM jobs').n[0]:,}")
st.subheader("Hiring funnel"); st.bar_chart(q("SELECT stage,applications FROM mart_funnel").set_index("stage"))
st.subheader("Source effectiveness")
st.dataframe(q((ROOT/"sql/analytics/04_source_effectiveness.sql").read_text().split("
",1)[1]))
st.subheader("Skill demand vs supply (scarcest first)")
st.dataframe(q((ROOT/"sql/analytics/05_skill_gap.sql").read_text().split("
",1)[1]))
st.subheader("Cohort by application month")
st.line_chart(q((ROOT/"sql/analytics/03_cohort_by_month.sql").read_text().split("
",1)[1]).set_index("cohort_month")[["applications","reached_interview"]])
