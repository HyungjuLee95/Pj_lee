from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "PO Pulse"
    demo_mode: bool = True
    secret_key: str = "change-me-before-production-32chars"
    access_token_minutes: int = 480
    cors_origins_raw: str = "*"

    sap_po_base_url: str = ""
    sap_po_user: str = ""
    sap_po_password: str = ""
    sap_po_port: int = 50000
    sap_dir_base_url: str = ""
    sap_dir_auth_basic: str = ""

    oracle_dsn: str = ""
    oracle_user: str = ""
    oracle_password: str = ""
    hana_host: str = ""
    hana_port: int = 30015
    hana_user: str = ""
    hana_password: str = ""
    database_url: str = "sqlite:///./po_pulse.db"
    backup_dir: str = "./DB_backup"

    @property
    def cors_origins(self) -> list[str]:
        return [value.strip() for value in self.cors_origins_raw.split(",") if value.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
