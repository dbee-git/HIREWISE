"""Generate README charts (docs/img/*.png) from the seeded warehouse.

Run after a full rebuild:  python -m src.charts
Every chart is plotted from the same analytics SQL the dashboard/API serve.
Data is synthetic (seeded generator, seed 42) and labelled on each chart.
"""
import pathlib

import duckdb
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "docs/img"
NAVY, TEAL, AMBER = "#1f3a5f", "#1b998b", "#e8a13a"
plt.rcParams.update({"figure.dpi": 150, "axes.spines.top": False,
                     "axes.spines.right": False, "font.size": 10})


def analytics(con, name):
    sql = "\n".join(l for l in (ROOT / "sql/analytics" / name).read_text().splitlines()
                    if not l.strip().startswith("--"))
    return con.execute(sql).df()


def save(fig, name, total_apps):
    fig.text(0.99, 0.01, f"Synthetic seeded data · {total_apps:,} applications",
             ha="right", fontsize=8, color="#666666")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / name)
    plt.close(fig)
    print("wrote", OUT / name)


def main(db_path=None):
    con = duckdb.connect(str(db_path or ROOT / "hirewise.duckdb"), read_only=True)
    total = con.execute("SELECT COUNT(*) FROM applications").fetchone()[0]

    funnel = analytics(con, "01_funnel_conversion.sql")
    fig, ax = plt.subplots(figsize=(7, 3.6))
    bars = ax.barh(funnel["stage"][::-1], funnel["at_stage"][::-1], color=NAVY)
    ax.bar_label(bars, labels=[f"{v:,}" for v in funnel["at_stage"][::-1]], padding=4)
    ax.set_xlabel("Applications currently at stage")
    ax.set_title("Hiring funnel (active stages)")
    ax.set_xlim(0, funnel["at_stage"].max() * 1.18)
    save(fig, "funnel.png", total)

    src = analytics(con, "04_source_effectiveness.sql").sort_values("hire_rate_pct")
    fig, ax = plt.subplots(figsize=(7, 3.6))
    bars = ax.barh(src["source"], src["hire_rate_pct"], color=TEAL)
    ax.bar_label(bars, labels=[f"{v:.2f}%  ({int(h):,} hires)"
                               for v, h in zip(src["hire_rate_pct"], src["hires"])],
                 padding=4)
    ax.set_xlabel("Hire rate (% of applications)")
    ax.set_title("Source effectiveness: hire rate by source")
    ax.set_xlim(0, src["hire_rate_pct"].max() * 1.45)
    save(fig, "source_effectiveness.png", total)

    cohort = analytics(con, "03_cohort_by_month.sql")
    fig, ax = plt.subplots(figsize=(7, 3.6))
    ax.plot(cohort["cohort_month"], cohort["applications"], color=NAVY,
            marker="o", label="Applications")
    ax.plot(cohort["cohort_month"], cohort["reached_interview"], color=AMBER,
            marker="o", label="Reached interview")
    ax.fill_between(cohort["cohort_month"], cohort["applications"],
                    color=NAVY, alpha=0.08)
    ax.set_ylabel("Applications")
    ax.set_title("Monthly application cohorts")
    ax.legend(frameon=False)
    fig.autofmt_xdate(rotation=30)
    save(fig, "cohort.png", total)
    con.close()


if __name__ == "__main__":
    main()
