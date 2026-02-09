"""Page 2 — Menu Performance: ranking, scatter, heatmap, detail table."""

import streamlit as st

from dashboard.components.charts import bar_chart, heatmap_chart, scatter_chart
from dashboard.components.data_table import render_data_table
from dashboard.components.filters import FilterState
from dashboard.database.queries import get_menu_ranking, get_menu_scatter, get_menu_site_heatmap


def render(filters: FilterState) -> None:
    """Render the menu performance page.

    Args:
        filters: Current filter state from sidebar.
    """
    st.header("Performance des menus")
    st.caption(
        "Analysez la popularite, le gaspillage et la satisfaction pour chaque menu — "
        "identifiez les menus a conserver, optimiser ou retirer."
    )

    ranking = get_menu_ranking(filters.site_ids)

    if ranking.empty:
        st.warning("Aucune donnee de performance disponible.")
        return

    # --- Top menus by popularity ---
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Classement par popularite")
        top_10 = ranking.head(10)
        fig_ranking = bar_chart(
            top_10,
            x="menu_name",
            y="total_orders",
            title="Top 10 menus — nombre de commandes",
            y_label="Commandes",
        )
        fig_ranking.update_layout(xaxis_tickangle=-45)
        st.plotly_chart(fig_ranking, use_container_width=True)

    with col2:
        st.subheader("Satisfaction moyenne")
        top_satisfaction = ranking.sort_values("avg_satisfaction", ascending=False).head(10)
        fig_sat = bar_chart(
            top_satisfaction,
            x="menu_name",
            y="avg_satisfaction",
            title="Top 10 menus — satisfaction client",
            y_label="Score (/ 5)",
        )
        fig_sat.update_layout(xaxis_tickangle=-45)
        st.plotly_chart(fig_sat, use_container_width=True)

    st.markdown("---")

    # --- Scatter: popularity vs waste ---
    st.subheader("Popularite vs Gaspillage")
    st.caption(
        "Les menus en haut a droite sont populaires mais gaspilles — "
        "ils meritent une optimisation des portions."
    )

    scatter_data = get_menu_scatter(filters.site_ids)
    fig_scatter = scatter_chart(
        scatter_data,
        x="total_orders",
        y="avg_waste_rate",
        size="avg_satisfaction",
        text="menu_name",
        title="Chaque bulle = un menu (taille = satisfaction)",
        x_label="Commandes totales",
        y_label="Taux de gaspillage moyen (%)",
    )
    st.plotly_chart(fig_scatter, use_container_width=True)

    st.markdown("---")

    # --- Heatmap: site x menu ---
    st.subheader("Satisfaction par site et par menu")
    heatmap_data = get_menu_site_heatmap(filters.site_ids)

    if not heatmap_data.empty:
        fig_heatmap = heatmap_chart(
            heatmap_data,
            x="site_name",
            y="menu_name",
            z="avg_satisfaction",
            title="Score de satisfaction (site x menu)",
        )
        fig_heatmap.update_layout(height=600)
        st.plotly_chart(fig_heatmap, use_container_width=True)

    st.markdown("---")

    # --- Detail table ---
    display_df = ranking.rename(columns={
        "menu_name": "Menu",
        "category": "Categorie",
        "total_orders": "Commandes",
        "avg_waste_rate": "Gaspillage (%)",
        "avg_satisfaction": "Satisfaction",
    }).drop(columns=["menu_id"])

    render_data_table(
        display_df,
        title="Tableau detaille des menus",
        export_filename="menu_performance.csv",
    )
