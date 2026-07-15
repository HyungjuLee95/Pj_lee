from datetime import datetime, timezone

from app.core.config import settings
from app.demo.fixtures import CHANNELS


class MonitoringService:
    def summary(self) -> dict:
        if not settings.demo_mode:
            raise NotImplementedError(
                "Connect the live monitoring aggregate repository in monitoring_service.py"
            )
        counts = {"running": 0, "stopped": 0, "error": 0}
        for channel in CHANNELS:
            counts[channel["status"].lower()] += 1
        return {
            "channels": {"total": len(CHANNELS), **counts},
            "messages_today": 18_429,
            "error_messages": 27,
            "average_latency_ms": 124,
            "last_updated": datetime.now(timezone.utc).isoformat(),
        }
