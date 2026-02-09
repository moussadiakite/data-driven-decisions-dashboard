"""Centralized SQL queries — every query returns a pandas DataFrame."""

from datetime import date

import pandas as pd

from dashboard.database.connection import get_connection


# ---------------------------------------------------------------------------
# Dimension helpers
# ---------------------------------------------------------------------------

def get_sites() -> pd.DataFrame:
    """Return all sites."""
    conn = get_connection()
    return conn.execute("SELECT * FROM dim_sites ORDER BY site_id").df()


def get_menus() -> pd.DataFrame:
    """Return all menus."""
    conn = get_connection()
    return conn.execute("SELECT * FROM dim_menus ORDER BY menu_id").df()


def get_ingredients() -> pd.DataFrame:
    """Return all ingredients."""
    conn = get_connection()
    return conn.execute("SELECT * FROM dim_ingredients ORDER BY ingredient_id").df()


def get_suppliers() -> pd.DataFrame:
    """Return all suppliers."""
    conn = get_connection()
    return conn.execute("SELECT * FROM dim_suppliers ORDER BY supplier_id").df()


# ---------------------------------------------------------------------------
# Overview KPIs
# ---------------------------------------------------------------------------

def get_kpi_summary(
    date_from: date,
    date_to: date,
    site_ids: list[str] | None = None,
) -> pd.DataFrame:
    """Aggregate KPIs for the overview page.

    Returns a single-row DataFrame with:
        avg_cost_per_meal, total_meals, avg_waste_rate, avg_nutrition_score
    """
    conn = get_connection()
    site_filter = _site_filter(site_ids)
    return conn.execute(
        f"""
        SELECT
            ROUND(AVG(cost_per_meal_cents) / 100.0, 2) AS avg_cost_per_meal,
            SUM(meals_served)                           AS total_meals,
            ROUND(SUM(waste_cost_cents) * 100.0 / NULLIF(SUM(total_cost_cents), 0), 1) AS avg_waste_rate,
            (SELECT ROUND(AVG(
                CASE WHEN compliance_flag THEN 100 ELSE 40 END
            ), 0) FROM fct_nutritional_scores) AS avg_nutrition_score
        FROM fct_daily_food_costs
        WHERE date BETWEEN ? AND ?
        {site_filter}
        """,
        [date_from, date_to],
    ).df()


def get_kpi_summary_previous(
    date_from: date,
    date_to: date,
    site_ids: list[str] | None = None,
) -> pd.DataFrame:
    """Same KPIs but for the previous period of equal length (for trend deltas)."""
    delta = (date_to - date_from).days
    prev_from = date(
        date_from.year if date_from.month > 1 else date_from.year - 1,
        max(date_from.month - (delta // 30 + 1), 1),
        date_from.day,
    )
    prev_to = date_from
    return get_kpi_summary(prev_from, prev_to, site_ids)


# ---------------------------------------------------------------------------
# Cost trends
# ---------------------------------------------------------------------------

def get_daily_costs(
    date_from: date,
    date_to: date,
    site_ids: list[str] | None = None,
) -> pd.DataFrame:
    """Daily cost trend aggregated across selected sites."""
    conn = get_connection()
    site_filter = _site_filter(site_ids)
    return conn.execute(
        f"""
        SELECT
            date,
            SUM(total_cost_cents) / 100.0   AS total_cost,
            SUM(waste_cost_cents) / 100.0    AS waste_cost,
            SUM(meals_served)                AS meals_served,
            ROUND(SUM(total_cost_cents) * 1.0 / NULLIF(SUM(meals_served), 0) / 100.0, 2)
                AS cost_per_meal
        FROM fct_daily_food_costs
        WHERE date BETWEEN ? AND ?
        {site_filter}
        GROUP BY date
        ORDER BY date
        """,
        [date_from, date_to],
    ).df()


def get_monthly_costs(
    date_from: date,
    date_to: date,
    site_ids: list[str] | None = None,
) -> pd.DataFrame:
    """Monthly aggregated costs."""
    conn = get_connection()
    site_filter = _site_filter(site_ids)
    return conn.execute(
        f"""
        SELECT
            DATE_TRUNC('month', date)        AS month,
            SUM(total_cost_cents) / 100.0    AS total_cost,
            SUM(waste_cost_cents) / 100.0    AS waste_cost,
            SUM(meals_served)                AS meals_served,
            ROUND(SUM(total_cost_cents) * 1.0 / NULLIF(SUM(meals_served), 0) / 100.0, 2)
                AS cost_per_meal
        FROM fct_daily_food_costs
        WHERE date BETWEEN ? AND ?
        {site_filter}
        GROUP BY DATE_TRUNC('month', date)
        ORDER BY month
        """,
        [date_from, date_to],
    ).df()


def get_costs_by_site(
    date_from: date,
    date_to: date,
    site_ids: list[str] | None = None,
) -> pd.DataFrame:
    """Total cost breakdown by site."""
    conn = get_connection()
    site_filter = _site_filter(site_ids)
    return conn.execute(
        f"""
        SELECT
            f.site_id,
            s.site_name,
            s.site_type,
            SUM(f.total_cost_cents) / 100.0  AS total_cost,
            SUM(f.waste_cost_cents) / 100.0  AS waste_cost,
            SUM(f.meals_served)              AS meals_served,
            ROUND(SUM(f.total_cost_cents) * 1.0 / NULLIF(SUM(f.meals_served), 0) / 100.0, 2)
                AS cost_per_meal
        FROM fct_daily_food_costs f
        JOIN dim_sites s ON f.site_id = s.site_id
        WHERE f.date BETWEEN ? AND ?
        {site_filter}
        GROUP BY f.site_id, s.site_name, s.site_type
        ORDER BY total_cost DESC
        """,
        [date_from, date_to],
    ).df()


# ---------------------------------------------------------------------------
# Sparkline data (last 30 days)
# ---------------------------------------------------------------------------

def get_sparkline_cost(
    date_to: date,
    site_ids: list[str] | None = None,
) -> list[float]:
    """Return 30 daily cost-per-meal values for sparkline rendering."""
    conn = get_connection()
    site_filter = _site_filter(site_ids)
    df = conn.execute(
        f"""
        SELECT
            date,
            ROUND(SUM(total_cost_cents) * 1.0 / NULLIF(SUM(meals_served), 0) / 100.0, 2)
                AS cost_per_meal
        FROM fct_daily_food_costs
        WHERE date BETWEEN (? - INTERVAL '30 days') AND ?
        {site_filter}
        GROUP BY date
        ORDER BY date
        """,
        [date_to, date_to],
    ).df()
    return df["cost_per_meal"].tolist()


def get_sparkline_waste(
    date_to: date,
    site_ids: list[str] | None = None,
) -> list[float]:
    """Return 30 daily waste rate values for sparkline rendering."""
    conn = get_connection()
    site_filter = _site_filter(site_ids)
    df = conn.execute(
        f"""
        SELECT
            date,
            ROUND(SUM(waste_cost_cents) * 100.0 / NULLIF(SUM(total_cost_cents), 0), 1)
                AS waste_rate
        FROM fct_daily_food_costs
        WHERE date BETWEEN (? - INTERVAL '30 days') AND ?
        {site_filter}
        GROUP BY date
        ORDER BY date
        """,
        [date_to, date_to],
    ).df()
    return df["waste_rate"].tolist()


def get_sparkline_meals(
    date_to: date,
    site_ids: list[str] | None = None,
) -> list[float]:
    """Return 30 daily meals served for sparkline rendering."""
    conn = get_connection()
    site_filter = _site_filter(site_ids)
    df = conn.execute(
        f"""
        SELECT date, SUM(meals_served) AS meals
        FROM fct_daily_food_costs
        WHERE date BETWEEN (? - INTERVAL '30 days') AND ?
        {site_filter}
        GROUP BY date ORDER BY date
        """,
        [date_to, date_to],
    ).df()
    return df["meals"].tolist()


# ---------------------------------------------------------------------------
# Menu Performance
# ---------------------------------------------------------------------------

def get_menu_ranking(
    site_ids: list[str] | None = None,
) -> pd.DataFrame:
    """Rank menus by total orders."""
    conn = get_connection()
    site_filter = _site_filter(site_ids, alias="f")
    return conn.execute(
        f"""
        SELECT
            f.menu_id,
            m.menu_name,
            m.category,
            SUM(f.orders_count)                     AS total_orders,
            ROUND(AVG(f.waste_rate), 1)              AS avg_waste_rate,
            ROUND(AVG(f.satisfaction_score), 2)      AS avg_satisfaction
        FROM fct_menu_performance f
        JOIN dim_menus m ON f.menu_id = m.menu_id
        WHERE 1=1
        {site_filter}
        GROUP BY f.menu_id, m.menu_name, m.category
        ORDER BY total_orders DESC
        """,
        [],
    ).df()


def get_menu_scatter(
    site_ids: list[str] | None = None,
) -> pd.DataFrame:
    """Popularity (orders) vs waste rate per menu — for scatter plot."""
    return get_menu_ranking(site_ids)


def get_menu_site_heatmap(
    site_ids: list[str] | None = None,
) -> pd.DataFrame:
    """Menu × site satisfaction matrix for heatmap."""
    conn = get_connection()
    site_filter = _site_filter(site_ids, alias="f")
    return conn.execute(
        f"""
        SELECT
            m.menu_name,
            s.site_name,
            ROUND(AVG(f.satisfaction_score), 2) AS avg_satisfaction
        FROM fct_menu_performance f
        JOIN dim_menus m ON f.menu_id = m.menu_id
        JOIN dim_sites s ON f.site_id = s.site_id
        WHERE 1=1
        {site_filter}
        GROUP BY m.menu_name, s.site_name
        ORDER BY m.menu_name, s.site_name
        """,
        [],
    ).df()


# ---------------------------------------------------------------------------
# Nutrition
# ---------------------------------------------------------------------------

def get_nutritional_scores() -> pd.DataFrame:
    """All nutritional scores joined with menu info."""
    conn = get_connection()
    return conn.execute(
        """
        SELECT
            n.*,
            m.menu_name,
            m.category
        FROM fct_nutritional_scores n
        JOIN dim_menus m ON n.menu_id = m.menu_id
        ORDER BY n.menu_id
        """
    ).df()


def get_non_compliant_menus() -> pd.DataFrame:
    """Menus that fail nutritional compliance."""
    conn = get_connection()
    return conn.execute(
        """
        SELECT
            n.menu_id,
            m.menu_name,
            m.category,
            n.avg_calories,
            n.protein_ratio,
            n.carbs_ratio,
            n.fat_ratio,
            n.fiber_g
        FROM fct_nutritional_scores n
        JOIN dim_menus m ON n.menu_id = m.menu_id
        WHERE NOT n.compliance_flag
        ORDER BY n.menu_id
        """
    ).df()


def get_compliance_rate() -> float:
    """Percentage of menus that are nutritionally compliant."""
    conn = get_connection()
    row = conn.execute(
        """
        SELECT ROUND(
            SUM(CASE WHEN compliance_flag THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 0
        ) AS rate
        FROM fct_nutritional_scores
        """
    ).fetchone()
    return float(row[0]) if row else 0.0


# ---------------------------------------------------------------------------
# Cost Analysis (detailed)
# ---------------------------------------------------------------------------

def get_monthly_cost_trend(
    date_from: date,
    date_to: date,
    site_ids: list[str] | None = None,
) -> pd.DataFrame:
    """Monthly cost with waste breakdown for trend chart."""
    conn = get_connection()
    site_filter = _site_filter(site_ids)
    return conn.execute(
        f"""
        SELECT
            DATE_TRUNC('month', date)                  AS month,
            SUM(total_cost_cents - waste_cost_cents) / 100.0 AS food_cost,
            SUM(waste_cost_cents) / 100.0              AS waste_cost,
            SUM(total_cost_cents) / 100.0              AS total_cost
        FROM fct_daily_food_costs
        WHERE date BETWEEN ? AND ?
        {site_filter}
        GROUP BY DATE_TRUNC('month', date)
        ORDER BY month
        """,
        [date_from, date_to],
    ).df()


def get_cost_by_site_monthly(
    date_from: date,
    date_to: date,
    site_ids: list[str] | None = None,
) -> pd.DataFrame:
    """Monthly costs per site."""
    conn = get_connection()
    site_filter = _site_filter(site_ids)
    return conn.execute(
        f"""
        SELECT
            DATE_TRUNC('month', f.date) AS month,
            s.site_name,
            ROUND(SUM(f.total_cost_cents) * 1.0 / NULLIF(SUM(f.meals_served), 0) / 100.0, 2)
                AS cost_per_meal
        FROM fct_daily_food_costs f
        JOIN dim_sites s ON f.site_id = s.site_id
        WHERE f.date BETWEEN ? AND ?
        {site_filter}
        GROUP BY DATE_TRUNC('month', f.date), s.site_name
        ORDER BY month, s.site_name
        """,
        [date_from, date_to],
    ).df()


def get_waste_trend(
    date_from: date,
    date_to: date,
    site_ids: list[str] | None = None,
) -> pd.DataFrame:
    """Weekly waste rate trend."""
    conn = get_connection()
    site_filter = _site_filter(site_ids)
    return conn.execute(
        f"""
        SELECT
            DATE_TRUNC('week', date) AS week,
            ROUND(SUM(waste_cost_cents) * 100.0 / NULLIF(SUM(total_cost_cents), 0), 1)
                AS waste_rate
        FROM fct_daily_food_costs
        WHERE date BETWEEN ? AND ?
        {site_filter}
        GROUP BY DATE_TRUNC('week', date)
        ORDER BY week
        """,
        [date_from, date_to],
    ).df()


def get_supplier_comparison() -> pd.DataFrame:
    """Supplier comparison metrics."""
    conn = get_connection()
    return conn.execute(
        """
        SELECT
            supplier_id,
            supplier_name,
            region,
            quality_rating,
            avg_delivery_days
        FROM dim_suppliers
        ORDER BY quality_rating DESC
        """
    ).df()


# ---------------------------------------------------------------------------
# Site Comparison
# ---------------------------------------------------------------------------

def get_site_benchmarks(
    date_from: date,
    date_to: date,
) -> pd.DataFrame:
    """Comprehensive benchmarking across all sites."""
    conn = get_connection()
    return conn.execute(
        """
        WITH cost_stats AS (
            SELECT
                f.site_id,
                s.site_name,
                s.site_type,
                s.city,
                SUM(f.meals_served)              AS total_meals,
                ROUND(SUM(f.total_cost_cents) * 1.0 / NULLIF(SUM(f.meals_served), 0) / 100.0, 2)
                    AS cost_per_meal,
                ROUND(SUM(f.waste_cost_cents) * 100.0 / NULLIF(SUM(f.total_cost_cents), 0), 1)
                    AS waste_rate,
                SUM(f.total_cost_cents) / 100.0  AS total_cost
            FROM fct_daily_food_costs f
            JOIN dim_sites s ON f.site_id = s.site_id
            WHERE f.date BETWEEN ? AND ?
            GROUP BY f.site_id, s.site_name, s.site_type, s.city
        ),
        satisfaction_stats AS (
            SELECT
                site_id,
                ROUND(AVG(satisfaction_score), 2) AS avg_satisfaction
            FROM fct_menu_performance
            GROUP BY site_id
        )
        SELECT
            c.*,
            COALESCE(sa.avg_satisfaction, 0) AS avg_satisfaction
        FROM cost_stats c
        LEFT JOIN satisfaction_stats sa ON c.site_id = sa.site_id
        ORDER BY c.cost_per_meal
        """,
        [date_from, date_to],
    ).df()


def get_site_radar_data(
    date_from: date,
    date_to: date,
) -> pd.DataFrame:
    """Normalized metrics (0-100) for radar chart comparison."""
    benchmarks = get_site_benchmarks(date_from, date_to)
    if benchmarks.empty:
        return benchmarks

    df = benchmarks.copy()
    # Normalize: for cost and waste, lower is better (invert)
    for col in ["cost_per_meal", "waste_rate"]:
        col_min, col_max = df[col].min(), df[col].max()
        rng = col_max - col_min if col_max != col_min else 1
        df[f"{col}_score"] = ((col_max - df[col]) / rng * 100).round(0)

    # For satisfaction and meals, higher is better
    for col in ["avg_satisfaction", "total_meals"]:
        col_min, col_max = df[col].min(), df[col].max()
        rng = col_max - col_min if col_max != col_min else 1
        df[f"{col}_score"] = ((df[col] - col_min) / rng * 100).round(0)

    return df


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _site_filter(site_ids: list[str] | None, alias: str = "") -> str:
    """Build a SQL AND clause for site filtering."""
    if not site_ids:
        return ""
    prefix = f"{alias}." if alias else ""
    ids_str = ", ".join(f"'{s}'" for s in site_ids)
    return f"AND {prefix}site_id IN ({ids_str})"
