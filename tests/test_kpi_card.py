"""Tests for KPI card component internals."""

from dashboard.components.kpi_card import _build_sparkline_svg


def test_sparkline_svg_returns_svg():
    """Sparkline builder should return valid SVG markup."""
    data = [1.0, 2.0, 3.0, 2.5, 4.0]
    result = _build_sparkline_svg(data, "#10B981")
    assert "<svg" in result
    assert "polyline" in result
    assert "#10B981" in result


def test_sparkline_svg_handles_flat_data():
    """Sparkline should handle flat data without division by zero."""
    data = [5.0, 5.0, 5.0, 5.0]
    result = _build_sparkline_svg(data, "#3B82F6")
    assert "<svg" in result


def test_sparkline_svg_handles_two_points():
    """Sparkline should work with minimum 2 points."""
    data = [1.0, 3.0]
    result = _build_sparkline_svg(data, "#EF4444")
    assert "<svg" in result
