# Interview defense — basic terms
- **Normalization:** each fact stored once (company name only in companies), joins rebuild the picture; prevents update anomalies.
- **Constraints:** database rejects bad data itself — salary_max>=salary_min, one application per candidate+job, valid stage values.
- **Indexes:** lookup shortcuts on foreign keys/dates so joins and filters don't scan whole tables.
- **Window functions:** RANK() per job and rolling SUM() compute across related rows without collapsing them like GROUP BY.
- **Funnel:** count at each hiring stage; conversion = next stage / previous stage.
- **Cohort:** group by application month, compare conversion fairly across time.
- **Idempotent rebuild:** running twice gives same warehouse; safe to rerun after failure.
- **DuckDB vs PostgreSQL:** same SQL dialect family; DuckDB for local analytics demo, Postgres for multi-user production (identity keys, RLS, triggers).
- **Synthetic data:** seeded generator, labelled; findings demonstrate queries, not real hiring claims.
