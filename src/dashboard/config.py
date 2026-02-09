"""Application configuration using Pydantic Settings."""

from pathlib import Path

from pydantic_settings import BaseSettings

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    """Dashboard configuration loaded from environment variables."""

    app_title: str = "Restauration Collective — Tableau de Bord Analytique"
    app_icon: str = "🍽️"

    db_path: str = str(PROJECT_ROOT / "data" / "warehouse.duckdb")
    seed_dir: str = str(PROJECT_ROOT / "data" / "seed")

    default_date_start: str = "2024-07-01"
    default_date_end: str = "2024-12-31"

    model_config = {"env_prefix": "DASHBOARD_"}


settings = Settings()
