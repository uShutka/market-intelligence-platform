from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Market Intelligence & Competitor Analytics Platform"
    environment: str = "local"
    database_url: str = "sqlite:///./market_intelligence.db"
    auto_create_tables: bool = True

    scheduler_enabled: bool = False
    collection_interval_minutes: int = 60

    price_change_threshold_percent: float = 10.0
    anomaly_zscore_threshold: float = 2.0
    market_outlier_threshold_percent: float = 10.0

    csv_supplier_path: str = "data/supplier_prices.csv"
    mock_api_url: str | None = None

    telegram_bot_token: str | None = Field(default=None, repr=False)
    telegram_chat_id: str | None = None

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()
