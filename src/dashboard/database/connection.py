"""DuckDB connection manager (singleton)."""

from pathlib import Path

import duckdb

from dashboard.config import settings

_connection: duckdb.DuckDBPyConnection | None = None


def get_connection() -> duckdb.DuckDBPyConnection:
    """Return a singleton DuckDB connection, creating it if needed.

    The database file is created automatically by DuckDB on first access.
    If the warehouse file does not exist, the seed script should be run first.
    """
    global _connection
    if _connection is None:
        db_path = Path(settings.db_path)
        db_path.parent.mkdir(parents=True, exist_ok=True)
        _connection = duckdb.connect(str(db_path), read_only=False)
    return _connection


def close_connection() -> None:
    """Close the singleton connection."""
    global _connection
    if _connection is not None:
        _connection.close()
        _connection = None


def is_seeded() -> bool:
    """Check whether the database has been seeded with tables."""
    conn = get_connection()
    tables = conn.execute("SHOW TABLES").fetchall()
    return len(tables) >= 7
