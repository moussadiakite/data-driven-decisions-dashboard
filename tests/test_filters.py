"""Tests for filter state dataclass."""

from datetime import date

from dashboard.components.filters import FilterState


def test_filter_state_defaults():
    """FilterState should hold filter values."""
    fs = FilterState(
        date_from=date(2024, 7, 1),
        date_to=date(2024, 12, 31),
        site_ids=None,
        menu_type=None,
    )
    assert fs.date_from == date(2024, 7, 1)
    assert fs.site_ids is None


def test_filter_state_with_sites():
    """FilterState should accept a list of site IDs."""
    fs = FilterState(
        date_from=date(2024, 7, 1),
        date_to=date(2024, 12, 31),
        site_ids=["S001", "S002"],
        menu_type="lunch",
    )
    assert len(fs.site_ids) == 2
    assert fs.menu_type == "lunch"
