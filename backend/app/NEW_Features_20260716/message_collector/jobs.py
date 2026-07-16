from __future__ import annotations

from app.NEW_Features_20260716.message_collector.service import MessageCollectorService
from app.core.config import settings


def collect_configured_sids_job() -> list[dict[str, object]]:
    service = MessageCollectorService()
    results = []
    for sid in settings.new_collector_sids:
        # 순차 실행은 의도된 PO 부하 보호 정책이다.
        results.append(service.collect_once(sid))
    return results

