from __future__ import annotations

from datetime import datetime, timedelta, timezone

from app.core.config import settings
from app.services.sap_base import SapBaseService


class SapAuditService(SapBaseService):
    def get_audit_log(self, message_id: str, sid: str) -> list[dict]:
        if settings.demo_mode:
            return [
                {
                    "audit_status": "SUCCESS",
                    "audit_date": datetime.now(timezone.utc).isoformat(),
                    "audit_text": "Message processed successfully",
                    "message_id": message_id,
                    "sid": sid,
                }
            ]

        client = self.get_client("MONITOR", sid)
        # The PO v6 flow is intentionally kept as two operations:
        # getMessagesByIDs(...) -> messageKey -> getLogEntries(...).
        message_result = client.service.getMessagesByIDs(
            messageIds=[message_id], referenceIds=["0"], correlationIds=["0"]
        )
        message_keys = self._extract_message_keys(message_result)
        rows = []
        for key in dict.fromkeys(message_keys):
            logs = client.service.getLogEntries(
                messageKey=key,
                archive=False,
                maxResults=1000,
                olderThan=datetime.now(timezone.utc) - timedelta(days=30),
            )
            rows.extend(self._normalize_logs(logs, message_id, sid))
        return rows

    @staticmethod
    def _extract_message_keys(value: object) -> list[str]:
        keys: list[str] = []

        def walk(node: object) -> None:
            if isinstance(node, dict):
                for key, child in node.items():
                    if key.lower() == "messagekey" and child:
                        keys.append(str(child))
                    else:
                        walk(child)
            elif isinstance(node, (list, tuple)):
                for child in node:
                    walk(child)
            elif hasattr(node, "__values__"):
                walk(getattr(node, "__values__"))

        walk(value)
        return keys

    @staticmethod
    def _normalize_logs(value: object, message_id: str, sid: str) -> list[dict]:
        entries = value if isinstance(value, list) else [value]
        rows = []
        for entry in entries:
            values = getattr(entry, "__values__", entry if isinstance(entry, dict) else {})
            if not isinstance(values, dict):
                continue
            rows.append(
                {
                    "audit_status": values.get("status"),
                    "audit_date": str(values.get("time_stamp") or ""),
                    "audit_text": values.get("localized_text"),
                    "message_id": message_id,
                    "sid": sid,
                }
            )
        return rows
