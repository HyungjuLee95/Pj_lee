from __future__ import annotations

from app.core.config import settings
from app.new_integrations_20260716.demo_message_source import DemoMessageSource
from app.new_integrations_20260716.sap_message_source import (
    SapAdapterMessageMonitoringSource,
)


def build_message_source():
    if settings.demo_mode:
        return DemoMessageSource()
    return SapAdapterMessageMonitoringSource(
        base_url=settings.sap_po_base_url,
        username=settings.sap_po_user,
        password=settings.sap_po_password,
    )

