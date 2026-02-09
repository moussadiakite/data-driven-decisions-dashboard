"""Coherent color palette for all charts and components."""

# Primary palette — matches Streamlit dark theme
PRIMARY = "#3B82F6"       # Blue
SECONDARY = "#8B5CF6"     # Purple
ACCENT = "#10B981"        # Green
WARNING = "#F59E0B"       # Amber
DANGER = "#EF4444"        # Red
INFO = "#06B6D4"          # Cyan

# Neutral
TEXT = "#C9D1D9"
TEXT_MUTED = "#8B949E"
BG_DARK = "#0D1117"
BG_CARD = "#161B22"
BORDER = "#30363D"

# Chart palette (ordered for multi-series charts)
CHART_PALETTE = [
    "#3B82F6",  # Blue
    "#10B981",  # Green
    "#F59E0B",  # Amber
    "#EF4444",  # Red
    "#8B5CF6",  # Purple
    "#06B6D4",  # Cyan
    "#F97316",  # Orange
    "#EC4899",  # Pink
]

# Semantic colors for KPI deltas
DELTA_POSITIVE = "#10B981"
DELTA_NEGATIVE = "#EF4444"

# Heatmap color scale
HEATMAP_SCALE = [
    [0, "#1E3A5F"],
    [0.25, "#2563EB"],
    [0.5, "#3B82F6"],
    [0.75, "#60A5FA"],
    [1, "#93C5FD"],
]

# Site type colors
SITE_TYPE_COLORS = {
    "corporate": "#3B82F6",
    "school": "#10B981",
    "hospital": "#F59E0B",
    "senior_home": "#8B5CF6",
}

# Plotly layout defaults
PLOTLY_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(color=TEXT, family="sans-serif"),
    margin=dict(l=40, r=20, t=40, b=40),
    xaxis=dict(gridcolor=BORDER, zerolinecolor=BORDER),
    yaxis=dict(gridcolor=BORDER, zerolinecolor=BORDER),
    legend=dict(
        bgcolor="rgba(0,0,0,0)",
        font=dict(color=TEXT_MUTED),
    ),
)
