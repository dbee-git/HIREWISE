# PostgreSQL notes
Migrations in `../migrations/` use portable SQL and run on PostgreSQL 14+ and DuckDB.
Postgres-specific upgrades for production: `GENERATED ALWAYS AS IDENTITY` keys,
`CITEXT` emails, partial indexes (`WHERE stage='open'`), `pg_trgm` name search,
row-level security per company, and PL/pgSQL trigger to stamp stage-change history
into an `application_events` audit table.
