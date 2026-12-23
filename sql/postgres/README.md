# PostgreSQL path

The migrations in `../migrations/` and every query in `../analytics/` are
portable SQL: the identical files run on DuckDB (local demo default) and on
PostgreSQL 14+. `src/rebuild.py` picks the engine from `DATABASE_URL` —
unset means a local DuckDB file, set means PostgreSQL bulk-loaded via `COPY`
(idempotent: prior warehouse tables/views are dropped and rebuilt).

## Option A — docker-compose (local PostgreSQL 16)

```bash
docker compose up -d db
docker compose --profile load run --rm loader   # full seed: 250k candidates, 1.25M applications
docker compose exec db psql -U hirewise -d hirewise -c "SELECT * FROM mart_funnel;"
```

Or load from the host against the compose database:

```bash
DATABASE_URL=postgresql://hirewise:hirewise@localhost:5432/hirewise python -m src.rebuild
```

## Option B — Neon free tier (hosted PostgreSQL, no card)

1. Go to <https://neon.tech> → **Sign up** (GitHub login works).
2. **Create project**: name it `hirewise`, pick the region closest to you
   (e.g. AWS ap-southeast-1 Singapore), PostgreSQL 16, then **Create**.
3. On the project dashboard, open **Connect** and copy the connection string.
   It looks like
   `postgresql://<user>:<password>@ep-xxxx.<region>.aws.neon.tech/neondb?sslmode=require`.
   Keep `sslmode=require` — Neon requires TLS.
4. From this repo, load the warehouse (full scale, a couple of minutes):

   ```bash
   pip install -r requirements-full.txt
   DATABASE_URL='postgresql://<user>:<password>@ep-xxxx.<region>.aws.neon.tech/neondb?sslmode=require' \
     python -m src.rebuild
   ```

   For a quick smoke test first, add `--small` (5k candidates / 25k applications demo sample).
5. Verify in Neon's **SQL Editor** (left sidebar):

   ```sql
   SELECT * FROM mart_funnel ORDER BY applications DESC;
   SELECT COUNT(*) FROM applications;   -- 1250000 at full scale
   ```

6. Never commit the connection string. Pass it via the environment only;
   rotate the password in Neon → **Roles** if it ever leaks.

Free-tier note: Neon free projects auto-suspend when idle and wake on the
next connection, so the first query after a pause takes a few seconds.
The full warehouse measured ~368 MB on PostgreSQL 16 (1.25M applications
+ indexes), so it fits a small free-tier allowance but leaves little
headroom; if storage gets tight, load `--small` instead.

## Production upgrades (not in the portable migrations)

`GENERATED ALWAYS AS IDENTITY` keys, `CITEXT` emails, partial indexes
(`WHERE stage='hired'`), `pg_trgm` name search, row-level security per
company, and a PL/pgSQL trigger stamping stage-change history into an
`application_events` audit table.
