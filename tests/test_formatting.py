"""Tests for formatting utilities."""

from dashboard.utils.formatting import (
    format_delta,
    format_euros,
    format_number,
    format_percentage,
    format_score,
)


def test_format_euros_basic():
    """Basic euro formatting."""
    assert format_euros(4.52) == "4,52 \u20ac"


def test_format_euros_thousands():
    """Euro formatting with thousands."""
    assert format_euros(1234.50) == "1 234,50 \u20ac"


def test_format_euros_zero_decimals():
    """Euro formatting with no decimals."""
    assert format_euros(100.0, decimals=0) == "100 \u20ac"


def test_format_percentage():
    """Basic percentage formatting."""
    assert format_percentage(12.5) == "12,5 %"


def test_format_percentage_zero():
    """Zero percentage."""
    assert format_percentage(0.0) == "0,0 %"


def test_format_number_integer():
    """Integer formatting with space separator."""
    assert format_number(1234567) == "1 234 567"


def test_format_number_small():
    """Small number formatting."""
    assert format_number(42) == "42"


def test_format_delta_positive():
    """Positive delta should have + prefix."""
    delta_str, is_positive = format_delta(110, 100)
    assert is_positive is True
    assert delta_str.startswith("+")
    assert "10.0%" in delta_str


def test_format_delta_negative():
    """Negative delta should have - prefix."""
    delta_str, is_positive = format_delta(90, 100)
    assert is_positive is False
    assert "-" in delta_str


def test_format_delta_zero_previous():
    """Zero previous should return N/A."""
    delta_str, _ = format_delta(100, 0)
    assert delta_str == "N/A"


def test_format_score():
    """Score formatting."""
    assert format_score(85) == "85/100"
    assert format_score(42, 50) == "42/50"
