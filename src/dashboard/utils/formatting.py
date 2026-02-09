"""Formatting helpers for euros, percentages, dates, and numbers."""


def format_euros(value: float, decimals: int = 2) -> str:
    """Format a float as euros.

    Args:
        value: Amount in euros.
        decimals: Number of decimal places.

    Returns:
        Formatted string like "4,52 EUR".
    """
    formatted = f"{value:,.{decimals}f}".replace(",", " ").replace(".", ",")
    return f"{formatted} \u20ac"


def format_percentage(value: float, decimals: int = 1) -> str:
    """Format a float as a percentage.

    Args:
        value: Percentage value (e.g. 12.5 for 12.5%).
        decimals: Number of decimal places.

    Returns:
        Formatted string like "12,5 %".
    """
    formatted = f"{value:.{decimals}f}".replace(".", ",")
    return f"{formatted} %"


def format_number(value: int | float, decimals: int = 0) -> str:
    """Format a number with space as thousands separator.

    Args:
        value: Numeric value.
        decimals: Number of decimal places.

    Returns:
        Formatted string like "1 234 567".
    """
    if decimals == 0:
        return f"{int(value):,}".replace(",", " ")
    return f"{value:,.{decimals}f}".replace(",", " ").replace(".", ",")


def format_delta(current: float, previous: float) -> tuple[str, bool]:
    """Compute delta between current and previous values.

    Args:
        current: Current period value.
        previous: Previous period value.

    Returns:
        Tuple of (formatted delta string, is_positive).
    """
    if previous == 0:
        return ("N/A", True)
    delta = ((current - previous) / previous) * 100
    sign = "+" if delta >= 0 else ""
    return (f"{sign}{delta:.1f}%", delta >= 0)


def format_score(value: float, max_value: float = 100) -> str:
    """Format a score as fraction.

    Args:
        value: Score value.
        max_value: Maximum possible score.

    Returns:
        Formatted string like "85/100".
    """
    return f"{int(value)}/{int(max_value)}"
