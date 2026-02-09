"""Sidebar filters — date range, site selection, menu type."""

from dataclasses import dataclass
from datetime import date

import streamlit as st

from dashboard.database.queries import get_sites


@dataclass
class FilterState:
    """Current state of all sidebar filters."""

    date_from: date
    date_to: date
    site_ids: list[str] | None
    menu_type: str | None


def render_filters() -> FilterState:
    """Render sidebar filters and return the current selection.

    Returns:
        FilterState with the user's current filter choices.
    """
    st.sidebar.header("Filtres")

    # Date range
    st.sidebar.subheader("Periode")
    col1, col2 = st.sidebar.columns(2)
    date_from = col1.date_input(
        "Du",
        value=date(2024, 7, 1),
        min_value=date(2024, 1, 1),
        max_value=date(2024, 12, 31),
    )
    date_to = col2.date_input(
        "Au",
        value=date(2024, 12, 31),
        min_value=date(2024, 1, 1),
        max_value=date(2024, 12, 31),
    )

    # Site selection
    st.sidebar.subheader("Sites")
    sites_df = get_sites()
    site_options = dict(zip(sites_df["site_id"], sites_df["site_name"]))
    selected_sites = st.sidebar.multiselect(
        "Choisir les sites",
        options=list(site_options.keys()),
        format_func=lambda x: site_options[x],
        default=None,
        placeholder="Tous les sites",
    )

    # Menu type
    st.sidebar.subheader("Type de menu")
    menu_type = st.sidebar.selectbox(
        "Type",
        options=["Tous", "lunch", "dinner"],
        index=0,
    )

    return FilterState(
        date_from=date_from,
        date_to=date_to,
        site_ids=selected_sites if selected_sites else None,
        menu_type=menu_type if menu_type != "Tous" else None,
    )
