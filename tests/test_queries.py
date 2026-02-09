"""Tests for centralized SQL queries."""

from datetime import date

from dashboard.database.queries import (
    get_compliance_rate,
    get_costs_by_site,
    get_daily_costs,
    get_kpi_summary,
    get_menu_ranking,
    get_menu_site_heatmap,
    get_menus,
    get_monthly_costs,
    get_non_compliant_menus,
    get_nutritional_scores,
    get_site_benchmarks,
    get_site_radar_data,
    get_sites,
    get_sparkline_cost,
    get_supplier_comparison,
    get_waste_trend,
)


def test_get_sites_returns_expected_columns():
    """get_sites should return site_id, site_name, etc."""
    df = get_sites()
    assert not df.empty
    assert "site_id" in df.columns
    assert "site_name" in df.columns
    assert "site_type" in df.columns


def test_get_menus_returns_expected_columns():
    """get_menus should return menu_id, menu_name, etc."""
    df = get_menus()
    assert not df.empty
    assert "menu_id" in df.columns
    assert "menu_name" in df.columns


def test_get_kpi_summary(default_dates):
    """KPI summary should return avg_cost_per_meal and total_meals."""
    date_from, date_to = default_dates
    df = get_kpi_summary(date_from, date_to)
    assert not df.empty
    assert "avg_cost_per_meal" in df.columns
    assert "total_meals" in df.columns
    assert "avg_waste_rate" in df.columns
    assert df.iloc[0]["avg_cost_per_meal"] > 0


def test_get_kpi_summary_with_site_filter(default_dates):
    """KPI summary with site filter should return fewer meals."""
    date_from, date_to = default_dates
    all_sites = get_kpi_summary(date_from, date_to)
    one_site = get_kpi_summary(date_from, date_to, site_ids=["S001"])
    assert one_site.iloc[0]["total_meals"] < all_sites.iloc[0]["total_meals"]


def test_get_daily_costs(default_dates):
    """Daily costs should have date and cost columns."""
    date_from, date_to = default_dates
    df = get_daily_costs(date_from, date_to)
    assert not df.empty
    assert "date" in df.columns
    assert "total_cost" in df.columns
    assert "cost_per_meal" in df.columns


def test_get_monthly_costs(default_dates):
    """Monthly costs should aggregate by month."""
    date_from, date_to = default_dates
    df = get_monthly_costs(date_from, date_to)
    assert not df.empty
    assert len(df) <= 12  # max 12 months


def test_get_costs_by_site(default_dates):
    """Costs by site should group by site."""
    date_from, date_to = default_dates
    df = get_costs_by_site(date_from, date_to)
    assert not df.empty
    assert "site_name" in df.columns
    assert len(df) == 8  # 8 sites


def test_get_sparkline_cost():
    """Sparkline cost should return a list of floats."""
    values = get_sparkline_cost(date(2024, 12, 31))
    assert isinstance(values, list)
    assert len(values) > 0
    assert all(isinstance(v, float) for v in values)


def test_get_menu_ranking():
    """Menu ranking should have menu_name and total_orders."""
    df = get_menu_ranking()
    assert not df.empty
    assert "menu_name" in df.columns
    assert "total_orders" in df.columns
    # Should be sorted by orders descending
    assert df.iloc[0]["total_orders"] >= df.iloc[-1]["total_orders"]


def test_get_menu_site_heatmap():
    """Heatmap data should have menu_name, site_name, avg_satisfaction."""
    df = get_menu_site_heatmap()
    assert not df.empty
    assert "menu_name" in df.columns
    assert "site_name" in df.columns
    assert "avg_satisfaction" in df.columns


def test_get_nutritional_scores():
    """Nutritional scores should join with menu names."""
    df = get_nutritional_scores()
    assert not df.empty
    assert "menu_name" in df.columns
    assert "avg_calories" in df.columns
    assert "compliance_flag" in df.columns


def test_get_non_compliant_menus():
    """At least some menus should be non-compliant."""
    df = get_non_compliant_menus()
    assert not df.empty
    assert len(df) >= 3


def test_get_compliance_rate():
    """Compliance rate should be between 0 and 100."""
    rate = get_compliance_rate()
    assert 0 <= rate <= 100


def test_get_waste_trend(default_dates):
    """Waste trend should have week and waste_rate columns."""
    date_from, date_to = default_dates
    df = get_waste_trend(date_from, date_to)
    assert not df.empty
    assert "week" in df.columns
    assert "waste_rate" in df.columns


def test_get_supplier_comparison():
    """Supplier comparison should return 5 suppliers."""
    df = get_supplier_comparison()
    assert len(df) == 5
    assert "quality_rating" in df.columns


def test_get_site_benchmarks(default_dates):
    """Site benchmarks should return all sites with metrics."""
    date_from, date_to = default_dates
    df = get_site_benchmarks(date_from, date_to)
    assert len(df) == 8
    assert "cost_per_meal" in df.columns
    assert "waste_rate" in df.columns
    assert "avg_satisfaction" in df.columns


def test_get_site_radar_data(default_dates):
    """Radar data should have normalized scores."""
    date_from, date_to = default_dates
    df = get_site_radar_data(date_from, date_to)
    assert not df.empty
    assert "cost_per_meal_score" in df.columns
    assert "waste_rate_score" in df.columns
