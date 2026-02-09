"""Page 5 — Site Comparison: benchmarking, radar, rankings, best practices."""

import streamlit as st

from dashboard.components.charts import bar_chart, radar_chart
from dashboard.components.data_table import render_data_table
from dashboard.components.filters import FilterState
from dashboard.database.queries import get_site_benchmarks, get_site_radar_data
from dashboard.utils.colors import ACCENT, DANGER, WARNING
from dashboard.utils.formatting import format_euros, format_percentage


def render(filters: FilterState) -> None:
    """Render the site comparison page.

    Args:
        filters: Current filter state from sidebar.
    """
    st.header("Comparaison inter-sites")
    st.caption(
        "Benchmarking de tous les sites sur les metriques cles — "
        "identifiez les meilleures pratiques et les axes d'amelioration."
    )

    benchmarks = get_site_benchmarks(filters.date_from, filters.date_to)
    radar_data = get_site_radar_data(filters.date_from, filters.date_to)

    if benchmarks.empty:
        st.warning("Aucune donnee de benchmarking disponible.")
        return

    # --- Rankings ---
    st.subheader("Classement des sites")

    metric = st.selectbox(
        "Trier par",
        options=["cost_per_meal", "waste_rate", "avg_satisfaction", "total_meals"],
        format_func=lambda x: {
            "cost_per_meal": "Cout par repas",
            "waste_rate": "Taux de gaspillage",
            "avg_satisfaction": "Satisfaction client",
            "total_meals": "Volume de repas",
        }[x],
    )

    ascending = metric in ("cost_per_meal", "waste_rate")
    sorted_df = benchmarks.sort_values(metric, ascending=ascending)

    fig_ranking = bar_chart(
        sorted_df,
        x="site_name",
        y=metric,
        title=f"Classement — {metric.replace('_', ' ').title()}",
        y_label=metric.replace("_", " ").title(),
        color="site_type",
    )
    st.plotly_chart(fig_ranking, use_container_width=True)

    st.markdown("---")

    # --- Radar comparison ---
    st.subheader("Comparaison multi-axes")
    st.caption("Selectionnez jusqu'a 4 sites a comparer.")

    site_names = radar_data["site_name"].tolist()
    selected_sites = st.multiselect(
        "Sites a comparer",
        options=site_names,
        default=site_names[:3],
        max_selections=4,
    )

    if selected_sites:
        categories = ["Cout", "Gaspillage", "Satisfaction", "Volume"]
        values_list = []
        names = []

        for site_name in selected_sites:
            row = radar_data[radar_data["site_name"] == site_name].iloc[0]
            values_list.append([
                row["cost_per_meal_score"],
                row["waste_rate_score"],
                row["avg_satisfaction_score"],
                row["total_meals_score"],
            ])
            names.append(site_name)

        fig_radar = radar_chart(
            categories=categories,
            values_list=values_list,
            names=names,
            title="Score normalise (100 = meilleur)",
        )
        fig_radar.update_layout(height=500)
        st.plotly_chart(fig_radar, use_container_width=True)

    st.markdown("---")

    # --- Best practices ---
    st.subheader("Meilleures pratiques par site")

    best_cost = benchmarks.loc[benchmarks["cost_per_meal"].idxmin()]
    best_waste = benchmarks.loc[benchmarks["waste_rate"].idxmin()]
    best_satisfaction = benchmarks.loc[benchmarks["avg_satisfaction"].idxmax()]
    best_volume = benchmarks.loc[benchmarks["total_meals"].idxmax()]

    col1, col2 = st.columns(2)
    with col1:
        _best_practice_card(
            "Meilleur cout par repas",
            best_cost["site_name"],
            format_euros(best_cost["cost_per_meal"]),
            ACCENT,
        )
        _best_practice_card(
            "Meilleure satisfaction",
            best_satisfaction["site_name"],
            f"{best_satisfaction['avg_satisfaction']:.2f} / 5",
            ACCENT,
        )
    with col2:
        _best_practice_card(
            "Moins de gaspillage",
            best_waste["site_name"],
            format_percentage(best_waste["waste_rate"]),
            ACCENT,
        )
        _best_practice_card(
            "Plus grand volume",
            best_volume["site_name"],
            f"{int(best_volume['total_meals']):,} repas".replace(",", " "),
            WARNING,
        )

    st.markdown("---")

    # --- Detail table ---
    display_df = benchmarks.rename(columns={
        "site_name": "Site",
        "site_type": "Type",
        "city": "Ville",
        "total_meals": "Repas servis",
        "cost_per_meal": "Cout / repas (EUR)",
        "waste_rate": "Gaspillage (%)",
        "total_cost": "Cout total (EUR)",
        "avg_satisfaction": "Satisfaction (/ 5)",
    }).drop(columns=["site_id"])

    render_data_table(
        display_df,
        title="Tableau comparatif detaille",
        export_filename="site_comparison.csv",
    )


def _best_practice_card(title: str, site: str, value: str, color: str) -> None:
    """Render a small card highlighting a best practice."""
    st.markdown(
        f"""
        <div style="
            background: #161B22;
            border-left: 4px solid {color};
            border-radius: 8px;
            padding: 16px;
            margin-bottom: 12px;
        ">
            <div style="font-size: 0.8rem; color: #8B949E;">{title}</div>
            <div style="font-size: 1.2rem; font-weight: 600; color: #C9D1D9;">{site}</div>
            <div style="font-size: 1rem; color: {color};">{value}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
