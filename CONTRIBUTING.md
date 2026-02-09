# Contributing

Thank you for your interest in contributing to the Data-Driven Decisions Dashboard!

## Development Setup

```bash
# Clone the repository
git clone https://github.com/moussadiakite/data-driven-decisions-dashboard.git
cd data-driven-decisions-dashboard

# Install in development mode
pip install -e ".[dev]"

# Install pre-commit hooks
pre-commit install

# Seed the database and run
make seed
make run
```

## Project Structure

- **`src/dashboard/pages/`** — One file per dashboard page
- **`src/dashboard/components/`** — Reusable Streamlit components
- **`src/dashboard/database/queries.py`** — All SQL queries (never write SQL in pages)
- **`src/dashboard/utils/colors.py`** — Color palette (never hardcode colors in pages)

## Code Style

- **Linter**: Ruff (`make lint`)
- **Type hints**: Required on all functions
- **Docstrings**: Google-style
- **SQL**: Centralized in `queries.py`, never inline in pages

## Adding a New Page

1. Create `src/dashboard/pages/my_page.py` with a `render(filters: FilterState)` function
2. Import and register it in `src/dashboard/pages/__init__.py`
3. Add it to the navigation dict in `src/dashboard/app.py`
4. Add tests in `tests/`

## Running Tests

```bash
make test
```

## Pull Request Process

1. Create a feature branch from `main`
2. Make your changes
3. Ensure `make lint` and `make test` pass
4. Open a PR using the template
