"""Page 1 — Overview: KPIs, cost trends, site breakdown."""

import streamlit as st

from dashboard.components.charts import bar_chart, line_chart
from dashboard.components.filters import FilterState
from dashboard.components.kpi_card import render_kpi_card
from dashboard.database.queries import (
    get_costs_by_site,
    get_daily_costs,
    get_kpi_summary,
    get_kpi_summary_previous,
    get_sparkline_cost,
    get_sparkline_meals,
    get_sparkline_waste,
)
from dashboard.utils.formatting import (
    format_delta,
    format_euros,
    format_number,
    format_percentage,
    format_score,
)


def render(filters: FilterState) -> None:
    """Render the overview page.

    Args:
        filters: Current filter state from sidebar.
    """
    st.header("Vue d'ensemble")
    st.caption(
        "Indicateurs cles de performance de la restauration collective — "
        "tous sites confondus ou filtres par selection."
    )

    # --- KPIs ---
    kpi = get_kpi_summary(filters.date_from, filters.date_to, filters.site_ids)
    kpi_prev = get_kpi_summary_previous(filters.date_from, filters.date_to, filters.site_ids)

    if kpi.empty:
        st.warning("Aucune donnee pour la periode selectionnee.")
        return

    row = kpi.iloc[0]
    prev_row = kpi_prev.iloc[0] if not kpi_prev.empty else row

    spark_cost = get_sparkline_cost(filters.date_to, filters.site_ids)
    spark_waste = get_sparkline_waste(filters.date_to, filters.site_ids)
    spark_meals = get_sparkline_meals(filters.date_to, filters.site_ids)

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        delta_str, is_pos = format_delta(row["avg_cost_per_meal"], prev_row["avg_cost_per_meal"])
        render_kpi_card(
            label="Cout moyen / repas",
            value=format_euros(row["avg_cost_per_meal"]),
            delta=delta_str,
            delta_positive=is_pos,
            sparkline_data=spark_cost,
            inverse_delta=True,  # cost increase is bad
        )

    with col2:
        delta_str, is_pos = format_delta(row["avg_waste_rate"], prev_row["avg_waste_rate"])
        render_kpi_card(
            label="Taux de gaspillage",
            value=format_percentage(row["avg_waste_rate"]),
            delta=delta_str,
            delta_positive=is_pos,
            sparkline_data=spark_waste,
            inverse_delta=True,  # waste increase is bad
        )

    with col3:
        render_kpi_card(
            label="Score nutritionnel",
            value=format_score(row["avg_nutrition_score"]),
            delta=None,
            sparkline_data=None,
        )

    with col4:
        delta_str, is_pos = format_delta(row["total_meals"], prev_row["total_meals"])
        render_kpi_card(
            label="Repas servis",
            value=format_number(row["total_meals"]),
            delta=delta_str,
            delta_positive=is_pos,
            sparkline_data=spark_meals,
        )

    st.markdown("---")

    # --- Cost trend ---
    st.subheader("Evolution des couts sur la periode")
    daily_costs = get_daily_costs(filters.date_from, filters.date_to, filters.site_ids)

    if not daily_costs.empty:
        fig_trend = line_chart(
            daily_costs,
            x="date",
            y="cost_per_meal",
            title="Cout par repas (EUR)",
            y_label="EUR / repas",
        )
        st.plotly_chart(fig_trend, use_container_width=True)

    # --- Cost by site ---
    st.subheader("Repartition des couts par site")
    site_costs = get_costs_by_site(filters.date_from, filters.date_to, filters.site_ids)

    if not site_costs.empty:
        fig_sites = bar_chart(
            site_costs,
            x="site_name",
            y="cost_per_meal",
            title="Cout moyen par repas et par site (EUR)",
            y_label="EUR / repas",
            color="site_type",
        )
        st.plotly_chart(fig_sites, use_container_width=True)

        # Highlight anomaly
        max_cost_site = site_costs.loc[site_costs["cost_per_meal"].idxmax()]
        avg_cost = site_costs["cost_per_meal"].mean()
        if max_cost_site["cost_per_meal"] > avg_cost * 1.2:
            st.warning(
                f"**Alerte cout** : le site **{max_cost_site['site_name']}** a un cout par repas "
                f"de {format_euros(max_cost_site['cost_per_meal'])}, soit "
                f"{((max_cost_site['cost_per_meal'] / avg_cost) - 1) * 100:.0f}% au-dessus "
                f"de la moyenne ({format_euros(avg_cost)}). Une investigation est recommandee."
            )
