"""Page 4 — Cost Analysis: breakdown, trends, forecasts, supplier comparison."""

import pandas as pd
import streamlit as st

from dashboard.components.charts import bar_chart, line_chart, scatter_chart, stacked_bar_chart
from dashboard.components.data_table import render_data_table
from dashboard.components.filters import FilterState
from dashboard.database.queries import (
    get_cost_by_site_monthly,
    get_monthly_cost_trend,
    get_supplier_comparison,
    get_waste_trend,
)
from dashboard.utils.formatting import format_euros, format_percentage


def render(filters: FilterState) -> None:
    """Render the cost analysis page.

    Args:
        filters: Current filter state from sidebar.
    """
    st.header("Analyse des couts")
    st.caption(
        "Decomposition des couts alimentaires, tendances mensuelles, "
        "evolution du gaspillage et comparaison fournisseurs."
    )

    # --- Cost breakdown: food vs waste ---
    st.subheader("Decomposition mensuelle : cout alimentaire vs gaspillage")
    monthly = get_monthly_cost_trend(filters.date_from, filters.date_to, filters.site_ids)

    if monthly.empty:
        st.warning("Aucune donnee de cout disponible.")
        return

    fig_breakdown = stacked_bar_chart(
        monthly,
        x="month",
        y_columns=["food_cost", "waste_cost"],
        labels=["Cout alimentaire", "Gaspillage"],
        title="Couts mensuels (EUR)",
        y_label="EUR",
    )
    st.plotly_chart(fig_breakdown, use_container_width=True)

    st.markdown("---")

    # --- Monthly cost per meal by site ---
    st.subheader("Cout par repas — tendance par site")
    site_monthly = get_cost_by_site_monthly(filters.date_from, filters.date_to, filters.site_ids)

    if not site_monthly.empty:
        fig_site_trend = line_chart(
            site_monthly,
            x="month",
            y="cost_per_meal",
            color="site_name",
            title="Cout par repas par site (EUR)",
            y_label="EUR / repas",
        )
        st.plotly_chart(fig_site_trend, use_container_width=True)

    st.markdown("---")

    # --- Waste rate trend with moving average ---
    st.subheader("Evolution du taux de gaspillage")
    waste = get_waste_trend(filters.date_from, filters.date_to, filters.site_ids)

    if not waste.empty:
        waste["moving_avg"] = waste["waste_rate"].rolling(window=4, min_periods=1).mean().round(1)

        fig_waste = line_chart(
            waste,
            x="week",
            y="waste_rate",
            title="Taux de gaspillage hebdomadaire (%)",
            y_label="%",
        )
        # Add moving average trace
        import plotly.graph_objects as go

        fig_waste.add_trace(go.Scatter(
            x=waste["week"],
            y=waste["moving_avg"],
            mode="lines",
            name="Moyenne mobile (4 sem.)",
            line=dict(color="#F59E0B", width=2, dash="dash"),
        ))
        st.plotly_chart(fig_waste, use_container_width=True)

        first_rate = waste["waste_rate"].iloc[0]
        last_rate = waste["waste_rate"].iloc[-1]
        if last_rate < first_rate:
            st.success(
                f"**Tendance positive** : le gaspillage est passe de "
                f"{format_percentage(first_rate)} a {format_percentage(last_rate)} "
                f"sur la periode — soit une reduction de "
                f"{format_percentage(first_rate - last_rate, 1)}."
            )

    st.markdown("---")

    # --- Supplier comparison ---
    st.subheader("Comparaison des fournisseurs")
    suppliers = get_supplier_comparison()

    if not suppliers.empty:
        col1, col2 = st.columns(2)

        with col1:
            fig_quality = bar_chart(
                suppliers,
                x="supplier_name",
                y="quality_rating",
                title="Note qualite fournisseurs (/ 5)",
                y_label="Note",
            )
            st.plotly_chart(fig_quality, use_container_width=True)

        with col2:
            fig_delivery = bar_chart(
                suppliers,
                x="supplier_name",
                y="avg_delivery_days",
                title="Delai de livraison moyen (jours)",
                y_label="Jours",
            )
            st.plotly_chart(fig_delivery, use_container_width=True)

        render_data_table(
            suppliers.rename(columns={
                "supplier_name": "Fournisseur",
                "region": "Region",
                "quality_rating": "Qualite (/ 5)",
                "avg_delivery_days": "Delai (jours)",
            }).drop(columns=["supplier_id"]),
            title="Tableau fournisseurs",
            export_filename="fournisseurs.csv",
        )
