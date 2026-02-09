# CLAUDE.md — Data-Driven Decisions Dashboard

## Project overview
Streamlit analytics dashboard for collective catering companies. Transforms raw data
(DuckDB, fed by dbt marts) into interactive dashboards for business decision-makers.

## Tech stack
- **Frontend**: Streamlit + Plotly
- **Database**: DuckDB (embedded analytical DB)
- **Config**: Pydantic Settings
- **Data**: CSV seed files simulating dbt mart outputs

## Key commands
- `make run` — Start the Streamlit app locally
- `make seed` — Populate DuckDB with demo data
- `make test` — Run pytest
- `make lint` — Run ruff linter
- `make docker-up` — Start with Docker Compose

## Architecture rules
- **No SQL inline in pages** — All queries live in `src/dashboard/database/queries.py`
- **Reusable components** — KPI cards, filters, charts in `src/dashboard/components/`
- **Typed queries** — Every query function returns a pandas DataFrame with typed parameters
- **Singleton DB connection** — Use `get_connection()` from `database/connection.py`

## File conventions
- Pages are prefixed with numbers: `01_overview.py`, `02_menu_performance.py`, etc.
- Google-style docstrings, type hints everywhere
- Colors defined in `utils/colors.py` — never hardcode hex in pages
