from __future__ import annotations

import json
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "PO Pulse"
    demo_mode: bool = True
    secret_key: str = "change-me-before-production-32chars"
    access_token_minutes: int = 480
    algorithm: str = "HS256"
    cors_origins_raw: str = "*"

    sap_po_base_url: str = ""
    sap_po_server_map_json: str = "{}"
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
    enable_scheduler: bool = False
    oracle_sync_minutes: int = 60
    user_sync_minutes: int = 60
    backup_hour: int = 0

    # 2026-07-16 신규 메시지 수집기. 기본은 꺼져 있으며 수동 API로 먼저 검증한다.
    new_collector_scheduler_enabled: bool = False
    new_collector_window_minutes: int = 5
    new_collector_overlap_minutes: int = 1
    new_collector_page_size: int = 100
    new_collector_min_split_seconds: int = 30
    new_message_retention_hours: int = 48
    new_long_running_minutes: int = 30
    new_collector_sids_raw: str = "POP,PMP,PEP,PDP"

    @property
    def cors_origins(self) -> list[str]:
        return [value.strip() for value in self.cors_origins_raw.split(",") if value.strip()]

    @property
    def sap_po_server_map(self) -> dict[str, str]:
        value = json.loads(self.sap_po_server_map_json or "{}")
        return {str(key).upper(): str(host) for key, host in value.items()}

    @property
    def new_collector_sids(self) -> list[str]:
        return [value.strip().upper() for value in self.new_collector_sids_raw.split(",") if value.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
