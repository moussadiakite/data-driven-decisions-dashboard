"""Page 3 — Nutrition: compliance gauges, non-compliant list, radar comparison."""

import streamlit as st

from dashboard.components.charts import gauge_chart, radar_chart
from dashboard.components.data_table import render_data_table
from dashboard.components.filters import FilterState
from dashboard.database.queries import (
    get_compliance_rate,
    get_non_compliant_menus,
    get_nutritional_scores,
)
from dashboard.utils.colors import ACCENT, DANGER
from dashboard.utils.formatting import format_percentage


# Nutritional targets (GEM-RCN French school catering guidelines)
TARGETS = {
    "avg_calories": {"min": 600, "max": 900, "label": "Calories (kcal)", "unit": " kcal", "gauge_max": 1200},
    "protein_ratio": {"min": 15, "max": 25, "label": "Proteines (%)", "unit": "%", "gauge_max": 50},
    "carbs_ratio": {"min": 45, "max": 60, "label": "Glucides (%)", "unit": "%", "gauge_max": 80},
    "fat_ratio": {"min": 25, "max": 35, "label": "Lipides (%)", "unit": "%", "gauge_max": 60},
    "fiber_g": {"min": 8, "max": 25, "label": "Fibres (g)", "unit": "g", "gauge_max": 30},
}


def render(filters: FilterState) -> None:
    """Render the nutrition compliance page.

    Args:
        filters: Current filter state from sidebar.
    """
    st.header("Conformite nutritionnelle")
    st.caption(
        "Suivi des criteres nutritionnels selon les recommandations GEM-RCN — "
        "chaque menu est evalue sur calories, proteines, glucides, lipides et fibres."
    )

    scores = get_nutritional_scores()
    compliance_rate = get_compliance_rate()

    if scores.empty:
        st.warning("Aucune donnee nutritionnelle disponible.")
        return

    # --- Compliance indicator ---
    col_rate, col_info = st.columns([1, 2])
    with col_rate:
        compliance_color = ACCENT if compliance_rate >= 80 else DANGER
        st.markdown(
            f"""
            <div style="text-align: center; padding: 20px;">
                <div style="font-size: 3rem; font-weight: 700; color: {compliance_color};">
                    {format_percentage(compliance_rate, 0)}
                </div>
                <div style="font-size: 1rem; color: #8B949E;">
                    de menus conformes
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col_info:
        st.info(
            "**Criteres de conformite GEM-RCN :**\n"
            "- Calories : 600 — 900 kcal\n"
            "- Proteines : 15 — 25 %\n"
            "- Glucides : 45 — 60 %\n"
            "- Lipides : 25 — 35 %\n"
            "- Fibres : ≥ 8 g"
        )

    st.markdown("---")

    # --- Gauge charts for average values ---
    st.subheader("Moyennes nutritionnelles (tous menus)")
    gauge_cols = st.columns(5)

    avg_values = {col: scores[col].mean() for col in TARGETS}

    for i, (col, target) in enumerate(TARGETS.items()):
        with gauge_cols[i]:
            fig = gauge_chart(
                value=round(avg_values[col], 1),
                title=target["label"],
                min_val=0,
                max_val=target["gauge_max"],
                target_min=target["min"],
                target_max=target["max"],
                suffix=target["unit"],
            )
            st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")

    # --- Non-compliant menus ---
    st.subheader("Menus non conformes")
    non_compliant = get_non_compliant_menus()

    if non_compliant.empty:
        st.success("Tous les menus sont conformes !")
    else:
        for _, menu in non_compliant.iterrows():
            reasons = _get_non_compliance_reasons(menu)
            with st.expander(f"**{menu['menu_name']}** ({menu['category']}) — {len(reasons)} critere(s)"):
                for reason in reasons:
                    st.markdown(f"- {reason}")

    st.markdown("---")

    # --- Radar comparison ---
    st.subheader("Comparaison radar d'un menu")
    menu_names = scores["menu_name"].tolist()
    selected_menu = st.selectbox("Selectionner un menu", menu_names)

    if selected_menu:
        menu_row = scores[scores["menu_name"] == selected_menu].iloc[0]

        # Normalize values to 0-100 for radar
        categories = ["Calories", "Proteines", "Glucides", "Lipides", "Fibres"]
        menu_values = [
            _normalize(menu_row["avg_calories"], 0, TARGETS["avg_calories"]["gauge_max"]),
            _normalize(menu_row["protein_ratio"], 0, TARGETS["protein_ratio"]["gauge_max"]),
            _normalize(menu_row["carbs_ratio"], 0, TARGETS["carbs_ratio"]["gauge_max"]),
            _normalize(menu_row["fat_ratio"], 0, TARGETS["fat_ratio"]["gauge_max"]),
            _normalize(menu_row["fiber_g"], 0, TARGETS["fiber_g"]["gauge_max"]),
        ]
        target_values = [
            _normalize((600 + 900) / 2, 0, TARGETS["avg_calories"]["gauge_max"]),
            _normalize((15 + 25) / 2, 0, TARGETS["protein_ratio"]["gauge_max"]),
            _normalize((45 + 60) / 2, 0, TARGETS["carbs_ratio"]["gauge_max"]),
            _normalize((25 + 35) / 2, 0, TARGETS["fat_ratio"]["gauge_max"]),
            _normalize((8 + 25) / 2, 0, TARGETS["fiber_g"]["gauge_max"]),
        ]

        fig_radar = radar_chart(
            categories=categories,
            values_list=[menu_values, target_values],
            names=[selected_menu, "Recommandation GEM-RCN"],
            title=f"Profil nutritionnel — {selected_menu}",
        )
        st.plotly_chart(fig_radar, use_container_width=True)


def _normalize(value: float, min_val: float, max_val: float) -> float:
    """Normalize a value to the 0-100 range."""
    rng = max_val - min_val if max_val != min_val else 1
    return max(0, min(100, ((value - min_val) / rng) * 100))


def _get_non_compliance_reasons(menu: "pd.Series") -> list[str]:  # type: ignore[name-defined]
    """Identify which nutritional criteria a menu fails."""
    reasons = []
    if menu["avg_calories"] < 600:
        reasons.append(f"Calories trop basses : {menu['avg_calories']} kcal (min. 600)")
    if menu["avg_calories"] > 900:
        reasons.append(f"Calories trop elevees : {menu['avg_calories']} kcal (max. 900)")
    if menu["protein_ratio"] < 15:
        reasons.append(f"Proteines insuffisantes : {menu['protein_ratio']}% (min. 15%)")
    if menu["protein_ratio"] > 25:
        reasons.append(f"Proteines trop elevees : {menu['protein_ratio']}% (max. 25%)")
    if menu["carbs_ratio"] < 45:
        reasons.append(f"Glucides insuffisants : {menu['carbs_ratio']}% (min. 45%)")
    if menu["carbs_ratio"] > 60:
        reasons.append(f"Glucides trop eleves : {menu['carbs_ratio']}% (max. 60%)")
    if menu["fat_ratio"] < 25:
        reasons.append(f"Lipides insuffisants : {menu['fat_ratio']}% (min. 25%)")
    if menu["fat_ratio"] > 35:
        reasons.append(f"Lipides trop eleves : {menu['fat_ratio']}% (max. 35%)")
    if menu["fiber_g"] < 8:
        reasons.append(f"Fibres insuffisantes : {menu['fiber_g']}g (min. 8g)")
    return reasons
