"""KPI card component — displays value, label, trend delta and sparkline."""

import streamlit as st

from dashboard.utils.colors import ACCENT, BG_CARD, BORDER, DANGER, TEXT, TEXT_MUTED


def render_kpi_card(
    label: str,
    value: str,
    delta: str | None = None,
    delta_positive: bool = True,
    sparkline_data: list[float] | None = None,
    inverse_delta: bool = False,
) -> None:
    """Render a styled KPI card with optional trend and sparkline.

    Args:
        label: KPI label (e.g. "Cost per Meal").
        value: Formatted value string (e.g. "4,52 EUR").
        delta: Delta string (e.g. "+3.2%"). None to hide.
        delta_positive: Whether the delta direction is positive.
        sparkline_data: List of numeric values for a mini sparkline.
        inverse_delta: If True, a positive delta is bad (e.g. cost increase).
    """
    is_good = delta_positive if not inverse_delta else not delta_positive
    delta_color = ACCENT if is_good else DANGER
    arrow = "\u2191" if delta_positive else "\u2193"

    sparkline_svg = ""
    if sparkline_data and len(sparkline_data) > 1:
        sparkline_svg = _build_sparkline_svg(sparkline_data, delta_color)

    delta_html = ""
    if delta:
        delta_html = f"""
        <div style="font-size: 0.85rem; color: {delta_color}; margin-top: 4px;">
            {arrow} {delta}
        </div>
        """

    st.markdown(
        f"""
        <div style="
            background: {BG_CARD};
            border: 1px solid {BORDER};
            border-radius: 12px;
            padding: 20px;
            text-align: center;
        ">
            <div style="font-size: 0.85rem; color: {TEXT_MUTED}; margin-bottom: 6px;">
                {label}
            </div>
            <div style="font-size: 1.8rem; font-weight: 700; color: {TEXT};">
                {value}
            </div>
            {delta_html}
            {sparkline_svg}
        </div>
        """,
        unsafe_allow_html=True,
    )


def _build_sparkline_svg(data: list[float], color: str) -> str:
    """Build a small inline SVG sparkline.

    Args:
        data: Numeric values.
        color: Stroke color hex.

    Returns:
        HTML string with an SVG element.
    """
    width, height = 120, 30
    min_val = min(data)
    max_val = max(data)
    rng = max_val - min_val if max_val != min_val else 1

    points = []
    for i, val in enumerate(data):
        x = (i / (len(data) - 1)) * width
        y = height - ((val - min_val) / rng) * height
        points.append(f"{x:.1f},{y:.1f}")

    polyline = " ".join(points)
    return f"""
    <div style="display: flex; justify-content: center; margin-top: 8px;">
        <svg width="{width}" height="{height}" viewBox="0 0 {width} {height}">
            <polyline
                points="{polyline}"
                fill="none"
                stroke="{color}"
                stroke-width="2"
                stroke-linecap="round"
                stroke-linejoin="round"
            />
        </svg>
    </div>
    """
