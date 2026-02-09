<!-- topics: streamlit, duckdb, analytics, dashboard, data-visualization, plotly, python, dbt, catering, business-intelligence -->
<!-- description: Streamlit analytics dashboard for collective catering — track menu performance, food costs, nutrition compliance and waste across sites. Powered by DuckDB. -->

# Data-Driven Decisions Dashboard

[![CI](https://github.com/moussadiakite/data-driven-decisions-dashboard/actions/workflows/ci.yml/badge.svg)](https://github.com/moussadiakite/data-driven-decisions-dashboard/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.30%2B-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![DuckDB](https://img.shields.io/badge/DuckDB-0.9%2B-FFF000?style=flat-square)](https://duckdb.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green?style=flat-square)](LICENSE)
[![Ruff](https://img.shields.io/badge/code%20style-ruff-000000?style=flat-square)](https://github.com/astral-sh/ruff)
[![Docker](https://img.shields.io/badge/docker-ready-2496ED?style=flat-square&logo=docker&logoColor=white)](docker-compose.yml)

**Transform raw operational data into actionable business insights.**

An interactive Streamlit dashboard for collective catering companies that turns SQL tables — previously accessible only to data engineers — into visual, decision-ready analytics for all stakeholders.

---

## The Problem

A collective catering company operates 8 sites (corporate offices, schools, hospitals, senior homes). They have 6 months of operational data on menus, costs, nutrition, and waste — but it lives in SQL tables that only engineers can query. **No one looks at it.** Decisions are made on gut feeling instead of data.

## The Solution

This dashboard democratizes the data. A single `docker-compose up` gives every decision-maker — from kitchen managers to the CFO — instant access to:

- Real-time cost tracking and anomaly detection
- Menu performance ranking and optimization opportunities
- Nutritional compliance monitoring (GEM-RCN standards)
- Waste reduction trends and forecasting
- Cross-site benchmarking and best practice identification

---

## Architecture

```mermaid
graph LR
    A[Operational Data] -->|dbt transforms| B[DuckDB Warehouse]
    B -->|SQL queries| C[Streamlit Dashboard]
    C -->|Interactive charts| D[Business Decisions]

    style A fill:#1E3A5F,stroke:#3B82F6,color:#C9D1D9
    style B fill:#1E3A5F,stroke:#F59E0B,color:#C9D1D9
    style C fill:#1E3A5F,stroke:#EF4444,color:#C9D1D9
    style D fill:#1E3A5F,stroke:#10B981,color:#C9D1D9
```

| Layer | Technology | Role |
|-------|-----------|------|
| **Data Warehouse** | DuckDB | Embedded analytical database — no server needed |
| **Transformations** | dbt (simulated via seed CSVs) | Clean, tested, documented data marts |
| **Visualization** | Streamlit + Plotly | Interactive dark-themed dashboard |
| **Configuration** | Pydantic Settings | Type-safe, env-configurable settings |

---

## Dashboard Pages

### 1. Overview
4 KPI cards with trend sparklines, 6-month cost evolution, per-site cost breakdown with automatic anomaly alerts.

### 2. Menu Performance
Menu ranking by popularity, scatter plot (popularity vs waste), satisfaction heatmap (menu x site), exportable detail table.

### 3. Nutritional Compliance
Gauge charts for each nutritional criterion (GEM-RCN standards), non-compliant menu list with reasons, radar comparison vs recommendations.

### 4. Cost Analysis
Monthly cost breakdown (food vs waste), per-site cost trends, waste rate evolution with 4-week moving average, supplier comparison (quality vs delivery time).

### 5. Site Comparison
Interactive benchmarking on all metrics, multi-axis radar chart (up to 4 sites), best practices identification, exportable comparison table.

<!-- Screenshots will be added here -->
<!-- ![Dashboard Overview](docs/screenshots/overview.png) -->

---

## Quick Start

### Docker (recommended)

```bash
docker-compose up
```

Open [http://localhost:8501](http://localhost:8501).

### Local

```bash
# Install
pip install -e .

# Seed demo data & run
make run
```

### Development

```bash
pip install -e ".[dev]"
pre-commit install
make test
make lint
```

---

## What Decisions Can You Make?

| Insight | Page | Action |
|---------|------|--------|
| Site X costs 30% more per meal than average | Overview | Investigate procurement, negotiate with suppliers |
| Menu "Curry de Legumes" has highest satisfaction + lowest waste | Menu Performance | Increase frequency, replicate recipe patterns |
| "Cassoulet Toulousain" has 24% waste rate | Menu Performance | Reduce portions, rework recipe, or retire |
| 4 menus fail nutritional compliance | Nutrition | Reformulate with dietician, replace non-compliant items |
| Waste dropped from 14% to 8% over 6 months | Cost Analysis | Document and share the improvement process |
| Site "Nantes" excels at waste reduction | Site Comparison | Study their practices, deploy across all sites |

---

## Project Structure

```
src/dashboard/
├── app.py                  # Streamlit entry point
├── config.py               # Pydantic settings
├── database/
│   ├── connection.py       # DuckDB singleton
│   ├── seed.py             # CSV → DuckDB loader
│   └── queries.py          # All SQL queries (centralized)
├── pages/
│   ├── overview.py         # KPIs + trends
│   ├── menu_performance.py # Menu analytics
│   ├── nutrition.py        # Compliance monitoring
│   ├── cost_analysis.py    # Financial analysis
│   └── site_comparison.py  # Benchmarking
├── components/
│   ├── kpi_card.py         # KPI card with sparkline
│   ├── filters.py          # Sidebar filters
│   ├── charts.py           # Plotly chart builders
│   └── data_table.py       # Interactive table + CSV export
└── utils/
    ├── formatting.py       # EUR, %, number formatting
    └── colors.py           # Cohesive color palette
```

---

## Data Model

The seed data simulates dbt marts for a 6-month period across 8 sites:

| Table | Grain | Rows | Description |
|-------|-------|------|-------------|
| `dim_sites` | site | 8 | Sites with type, city, capacity |
| `dim_menus` | menu | 20 | French menu names, types, categories |
| `dim_ingredients` | ingredient | 30 | Ingredients with categories and costs |
| `dim_suppliers` | supplier | 5 | Suppliers with quality ratings |
| `fct_daily_food_costs` | site x date | ~1,200 | Daily meals, costs, waste |
| `fct_menu_performance` | menu x site x week | ~760 | Orders, waste rate, satisfaction |
| `fct_nutritional_scores` | menu | 20 | Nutritional breakdown + compliance |

### Built-in Data Stories

The data contains realistic patterns for discovery:
- One site with abnormally high costs (Marseille school, +30%)
- A top-performing vegetarian menu (highest satisfaction, lowest waste)
- A declining waste trend over 6 months (14% → 8%)
- 4 nutritionally non-compliant menus with clear violations

---

## Contact

[![LinkedIn](https://img.shields.io/badge/LinkedIn-Moussa_Diakite-0A66C2?style=flat-square&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/moussadiakite1304/)
[![Email](https://img.shields.io/badge/Email-moussa.diakite1304%40gmail.com-EA4335?style=flat-square&logo=gmail&logoColor=white)](mailto:moussa.diakite1304@gmail.com)

---

## License

[MIT](LICENSE)
