"""Tests for the database seed process."""

from dashboard.database.connection import get_connection


def test_all_tables_created():
    """Seed should create all 7 expected tables."""
    conn = get_connection()
    tables = conn.execute("SHOW TABLES").fetchall()
    table_names = {t[0] for t in tables}

    expected = {
        "dim_sites",
        "dim_menus",
        "dim_ingredients",
        "dim_suppliers",
        "fct_daily_food_costs",
        "fct_menu_performance",
        "fct_nutritional_scores",
    }
    assert expected.issubset(table_names)


def test_dim_sites_has_8_rows():
    """dim_sites should contain 8 sites."""
    conn = get_connection()
    count = conn.execute("SELECT COUNT(*) FROM dim_sites").fetchone()[0]
    assert count == 8


def test_dim_menus_has_20_rows():
    """dim_menus should contain 20 menus."""
    conn = get_connection()
    count = conn.execute("SELECT COUNT(*) FROM dim_menus").fetchone()[0]
    assert count == 20


def test_dim_ingredients_has_30_rows():
    """dim_ingredients should contain 30 ingredients."""
    conn = get_connection()
    count = conn.execute("SELECT COUNT(*) FROM dim_ingredients").fetchone()[0]
    assert count == 30


def test_dim_suppliers_has_5_rows():
    """dim_suppliers should contain 5 suppliers."""
    conn = get_connection()
    count = conn.execute("SELECT COUNT(*) FROM dim_suppliers").fetchone()[0]
    assert count == 5


def test_fct_daily_food_costs_has_data():
    """fct_daily_food_costs should have over 1000 rows."""
    conn = get_connection()
    count = conn.execute("SELECT COUNT(*) FROM fct_daily_food_costs").fetchone()[0]
    assert count > 1000


def test_fct_menu_performance_has_data():
    """fct_menu_performance should have data."""
    conn = get_connection()
    count = conn.execute("SELECT COUNT(*) FROM fct_menu_performance").fetchone()[0]
    assert count > 500


def test_fct_nutritional_scores_has_20_rows():
    """fct_nutritional_scores should have 20 rows (one per menu)."""
    conn = get_connection()
    count = conn.execute("SELECT COUNT(*) FROM fct_nutritional_scores").fetchone()[0]
    assert count == 20
