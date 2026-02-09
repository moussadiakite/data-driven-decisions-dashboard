"""Main Streamlit application — entry point for the analytics dashboard."""

import streamlit as st

from dashboard.config import settings
from dashboard.database.connection import is_seeded
from dashboard.database.seed import seed_database
from dashboard.components.filters import render_filters
from dashboard.pages import (
    overview,
    menu_performance,
    nutrition,
    cost_analysis,
    site_comparison,
)


def main() -> None:
    """Application entry point."""
    st.set_page_config(
        page_title=settings.app_title,
        page_icon=settings.app_icon,
        layout="wide",
        initial_sidebar_state="expanded",
    )

    # Auto-seed on first run
    if not is_seeded():
        with st.spinner("Initialisation de la base de donnees..."):
            seed_database()

    # Sidebar: branding + filters
    st.sidebar.title(f"{settings.app_icon} {settings.app_title}")
    st.sidebar.markdown("---")

    filters = render_filters()

    st.sidebar.markdown("---")
    st.sidebar.caption(
        "Donnees de demonstration — 8 sites, 6 mois.\n\n"
        "Source : marts dbt simulant une restauration collective."
    )

    # Navigation
    pages = {
        "Vue d'ensemble": overview,
        "Performance des menus": menu_performance,
        "Conformite nutritionnelle": nutrition,
        "Analyse des couts": cost_analysis,
        "Comparaison inter-sites": site_comparison,
    }

    selected_page = st.sidebar.radio(
        "Navigation",
        options=list(pages.keys()),
        label_visibility="collapsed",
    )

    # Render selected page
    pages[selected_page].render(filters)


if __name__ == "__main__":
    main()
