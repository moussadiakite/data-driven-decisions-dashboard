"""Pytest fixtures — in-memory DuckDB for isolated test runs."""

from datetime import date

import pytest

import dashboard.database.connection as conn_module
from dashboard.database.connection import get_connection, close_connection
from dashboard.database.seed import seed_database


@pytest.fixture(autouse=True)
def _reset_connection(tmp_path):
    """Use a temporary DuckDB file for each test session."""
    close_connection()

    import dashboard.config as cfg
    original_db = cfg.settings.db_path
    cfg.settings.db_path = str(tmp_path / "test.duckdb")

    # Reset singleton
    conn_module._connection = None

    seed_database(force=True)

    yield

    close_connection()
    conn_module._connection = None
    cfg.settings.db_path = original_db


@pytest.fixture
def default_dates() -> tuple[date, date]:
    """Return the default date range for testing."""
    return date(2024, 7, 1), date(2024, 12, 31)
