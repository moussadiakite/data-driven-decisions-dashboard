"""Standardized Plotly chart builders with a cohesive theme."""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from dashboard.utils.colors import (
    ACCENT,
    CHART_PALETTE,
    DANGER,
    HEATMAP_SCALE,
    INFO,
    PLOTLY_LAYOUT,
    PRIMARY,
    SECONDARY,
    WARNING,
)


def line_chart(
    df: pd.DataFrame,
    x: str,
    y: str,
    title: str = "",
    y_label: str = "",
    color: str | None = None,
) -> go.Figure:
    """Create a styled line chart.

    Args:
        df: Source DataFrame.
        x: Column name for x-axis.
        y: Column name for y-axis.
        title: Chart title.
        y_label: Y-axis label.
        color: Column for color grouping.
    """
    if color:
        fig = px.line(df, x=x, y=y, color=color, color_discrete_sequence=CHART_PALETTE)
    else:
        fig = px.line(df, x=x, y=y)
        fig.update_traces(line=dict(color=PRIMARY, width=2.5))

    fig.update_layout(
        title=title,
        yaxis_title=y_label,
        **PLOTLY_LAYOUT,
    )
    return fig


def bar_chart(
    df: pd.DataFrame,
    x: str,
    y: str,
    title: str = "",
    y_label: str = "",
    color: str | None = None,
    horizontal: bool = False,
) -> go.Figure:
    """Create a styled bar chart.

    Args:
        df: Source DataFrame.
        x: Column for x-axis.
        y: Column for y-axis.
        title: Chart title.
        y_label: Y-axis label.
        color: Column for color grouping.
        horizontal: If True, render horizontal bars.
    """
    orientation = "h" if horizontal else "v"
    if horizontal:
        x, y = y, x

    if color:
        fig = px.bar(
            df, x=x, y=y, color=color,
            color_discrete_sequence=CHART_PALETTE,
            orientation=orientation,
        )
    else:
        fig = px.bar(df, x=x, y=y, orientation=orientation)
        fig.update_traces(marker_color=PRIMARY)

    fig.update_layout(
        title=title,
        yaxis_title=y_label,
        **PLOTLY_LAYOUT,
    )
    return fig


def stacked_bar_chart(
    df: pd.DataFrame,
    x: str,
    y_columns: list[str],
    labels: list[str],
    title: str = "",
    y_label: str = "",
) -> go.Figure:
    """Create a stacked bar chart from multiple columns.

    Args:
        df: Source DataFrame.
        x: Column for x-axis.
        y_columns: List of columns to stack.
        labels: Display labels for each stack segment.
        title: Chart title.
        y_label: Y-axis label.
    """
    fig = go.Figure()
    colors = [PRIMARY, WARNING, DANGER, ACCENT, SECONDARY]

    for i, (col, label) in enumerate(zip(y_columns, labels)):
        fig.add_trace(go.Bar(
            x=df[x],
            y=df[col],
            name=label,
            marker_color=colors[i % len(colors)],
        ))

    fig.update_layout(
        barmode="stack",
        title=title,
        yaxis_title=y_label,
        **PLOTLY_LAYOUT,
    )
    return fig


def scatter_chart(
    df: pd.DataFrame,
    x: str,
    y: str,
    size: str | None = None,
    text: str | None = None,
    title: str = "",
    x_label: str = "",
    y_label: str = "",
) -> go.Figure:
    """Create a styled scatter plot.

    Args:
        df: Source DataFrame.
        x: Column for x-axis.
        y: Column for y-axis.
        size: Column for bubble size.
        text: Column for hover text labels.
        title: Chart title.
        x_label: X-axis label.
        y_label: Y-axis label.
    """
    fig = px.scatter(
        df, x=x, y=y,
        size=size,
        text=text,
        color_discrete_sequence=[PRIMARY],
    )
    fig.update_traces(
        textposition="top center",
        marker=dict(line=dict(width=1, color=SECONDARY)),
    )
    fig.update_layout(
        title=title,
        xaxis_title=x_label,
        yaxis_title=y_label,
        **PLOTLY_LAYOUT,
    )
    return fig


def heatmap_chart(
    df: pd.DataFrame,
    x: str,
    y: str,
    z: str,
    title: str = "",
) -> go.Figure:
    """Create a heatmap from a long-form DataFrame.

    Args:
        df: DataFrame with x, y, z columns.
        x: Column for x-axis categories.
        y: Column for y-axis categories.
        z: Column for values.
        title: Chart title.
    """
    pivot = df.pivot_table(index=y, columns=x, values=z, aggfunc="mean")

    fig = go.Figure(data=go.Heatmap(
        z=pivot.values,
        x=pivot.columns.tolist(),
        y=pivot.index.tolist(),
        colorscale=HEATMAP_SCALE,
        hovertemplate="%{y}<br>%{x}<br>Score: %{z:.2f}<extra></extra>",
    ))
    fig.update_layout(
        title=title,
        **PLOTLY_LAYOUT,
    )
    return fig


def gauge_chart(
    value: float,
    title: str,
    min_val: float = 0,
    max_val: float = 100,
    target_min: float | None = None,
    target_max: float | None = None,
    suffix: str = "",
) -> go.Figure:
    """Create a gauge (indicator) chart.

    Args:
        value: Current value.
        title: Gauge title.
        min_val: Minimum of the gauge range.
        max_val: Maximum of the gauge range.
        target_min: Lower bound of the "good" range.
        target_max: Upper bound of the "good" range.
        suffix: Unit suffix (e.g. "g", "%").
    """
    steps = []
    if target_min is not None and target_max is not None:
        steps = [
            {"range": [min_val, target_min], "color": "#1E3A5F"},
            {"range": [target_min, target_max], "color": "#10B98133"},
            {"range": [target_max, max_val], "color": "#EF444433"},
        ]

    in_range = True
    if target_min is not None and value < target_min:
        in_range = False
    if target_max is not None and value > target_max:
        in_range = False

    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=value,
        number={"suffix": suffix, "font": {"size": 24}},
        title={"text": title, "font": {"size": 14}},
        gauge={
            "axis": {"range": [min_val, max_val]},
            "bar": {"color": ACCENT if in_range else DANGER},
            "steps": steps,
            "threshold": {
                "line": {"color": WARNING, "width": 2},
                "thickness": 0.75,
                "value": (target_min + target_max) / 2 if target_min and target_max else value,
            },
        },
    ))
    fig.update_layout(
        height=220,
        margin=dict(l=20, r=20, t=50, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#C9D1D9"),
    )
    return fig


def radar_chart(
    categories: list[str],
    values_list: list[list[float]],
    names: list[str],
    title: str = "",
) -> go.Figure:
    """Create a radar (polar) chart for multi-axis comparison.

    Args:
        categories: Axis labels.
        values_list: List of value lists (one per series).
        names: Series names.
        title: Chart title.
    """
    fig = go.Figure()
    colors = [PRIMARY, ACCENT, WARNING, DANGER, SECONDARY, INFO]

    for i, (values, name) in enumerate(zip(values_list, names)):
        vals = list(values) + [values[0]]  # close the polygon
        cats = list(categories) + [categories[0]]
        fig.add_trace(go.Scatterpolar(
            r=vals,
            theta=cats,
            fill="toself",
            name=name,
            fillcolor=f"{colors[i % len(colors)]}22",
            line=dict(color=colors[i % len(colors)], width=2),
        ))

    fig.update_layout(
        title=title,
        polar=dict(
            bgcolor="rgba(0,0,0,0)",
            radialaxis=dict(visible=True, range=[0, 100], gridcolor="#30363D"),
            angularaxis=dict(gridcolor="#30363D"),
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#C9D1D9"),
        margin=dict(l=60, r=60, t=50, b=40),
    )
    return fig
