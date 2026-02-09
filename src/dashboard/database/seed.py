"""Seed script — loads CSV files into DuckDB warehouse."""

from pathlib import Path

from dashboard.config import settings
from dashboard.database.connection import get_connection

TABLES = [
    "dim_sites",
    "dim_menus",
    "dim_ingredients",
    "dim_suppliers",
    "fct_daily_food_costs",
    "fct_menu_performance",
    "fct_nutritional_scores",
]


def seed_database(force: bool = False) -> None:
    """Read CSV files from the seed directory and create DuckDB tables.

    Args:
        force: If True, drop existing tables before re-creating them.
    """
    conn = get_connection()
    seed_dir = Path(settings.seed_dir)

    for table_name in TABLES:
        csv_path = seed_dir / f"{table_name}.csv"
        if not csv_path.exists():
            raise FileNotFoundError(f"Seed file not found: {csv_path}")

        if force:
            conn.execute(f"DROP TABLE IF EXISTS {table_name}")

        existing = conn.execute(
            "SELECT COUNT(*) FROM information_schema.tables WHERE table_name = ?",
            [table_name],
        ).fetchone()

        if existing and existing[0] > 0 and not force:
            continue

        conn.execute(
            f"CREATE TABLE IF NOT EXISTS {table_name} AS SELECT * FROM read_csv_auto('{csv_path}')"
        )

    print(f"Database seeded with {len(TABLES)} tables at {settings.db_path}")


if __name__ == "__main__":
    seed_database()
