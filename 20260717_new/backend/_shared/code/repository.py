from __future__ import annotations

import math
from datetime import UTC, datetime, timedelta
from typing import Any, Iterable

from app.NEW_Features_20260716.error_signature import normalize_error
from app.new_integrations_20260716.message_contract import FINAL_STATUSES, NormalizedMessage
from app.shared_20260716.database import feature_connection


SYSTEM_ROWS = (
    ("ALL", "HQ0001", "ERP", "ERP", "FI"),
    ("ALL", "HQ0001", "ERP", "ERP", "CO"),
    ("ALL", "HQ0001", "ERP", "ERP", "MM"),
    ("ALL", "HQ0001", "ERP", "ERP", "SD"),
    ("ALL", "HQ0164", "GMDM", "GMDM", "MATERIAL"),
    ("ALL", "HQ0164", "GMDM", "GMDM", "CUSTOMER"),
    ("POP", "HQ1001", "POP", "POP", "CORE"),
    ("PMP", "HQ1002", "PMP", "PMP", "CORE"),
    ("PEP", "HQ1003", "PEP", "PEP", "CORE"),
    ("PDP", "HQ1004", "PDP", "PDP", "CORE"),
)

INTERFACE_ROWS = (
    ("POP", "IF_ERP_GMDM_MATERIAL", "http://company/interfaces/HQ0001/HQ0164", "HQ0001", "HQ0164", "ERP-MM", "BS_ERP", "BS_GMDM"),
    ("PMP", "IF_ERP_GMDM_CUSTOMER", "http://company/interfaces/HQ0001/HQ0164", "HQ0001", "HQ0164", "ERP-SD", "BS_ERP", "BS_GMDM"),
    ("PEP", "IF_GMDM_ERP_MASTER", "http://company/interfaces/HQ0164/HQ0001", "HQ0164", "HQ0001", "GMDM-MATERIAL", "BS_GMDM", "BS_ERP"),
    ("PDP", "IF_GMDM_ERP_CUSTOMER", "http://company/interfaces/HQ0164/HQ0001", "HQ0164", "HQ0001", "GMDM-CUSTOMER", "BS_GMDM", "BS_ERP"),
    ("POP", "IF_POP_ERP_ORDER", "http://company/interfaces/HQ1001/HQ0001", "HQ1001", "HQ0001", "POP", "BS_POP", "BS_ERP"),
    ("PMP", "IF_PMP_GMDM_STATUS", "http://company/interfaces/HQ1002/HQ0164", "HQ1002", "HQ0164", "PMP", "BS_PMP", "BS_GMDM"),
    ("PEP", "IF_PEP_ERP_RESULT", "http://company/interfaces/HQ1003/HQ0001", "HQ1003", "HQ0001", "PEP", "BS_PEP", "BS_ERP"),
    ("PDP", "IF_PDP_GMDM_PLAN", "http://company/interfaces/HQ1004/HQ0164", "HQ1004", "HQ0164", "PDP", "BS_PDP", "BS_GMDM"),
    ("POP", "IF_ERP_POP_CONFIRM", "http://company/interfaces/HQ0001/HQ1001", "HQ0001", "HQ1001", "ERP-SD", "BS_ERP", "BS_POP"),
    ("PMP", "IF_GMDM_PMP_MATERIAL", "http://company/interfaces/HQ0164/HQ1002", "HQ0164", "HQ1002", "GMDM-MATERIAL", "BS_GMDM", "BS_PMP"),
    ("PEP", "IF_ERP_PEP_COST", "http://company/interfaces/HQ0001/HQ1003", "HQ0001", "HQ1003", "ERP-CO", "BS_ERP", "BS_PEP"),
    ("PDP", "IF_ERP_PDP_PLAN", "http://company/interfaces/HQ0001/HQ1004", "HQ0001", "HQ1004", "ERP-PP", "BS_ERP", "BS_PDP"),
)


def _rows(values: Iterable[Any]) -> list[dict[str, Any]]:
    return [dict(row) for row in values]


def _utc_now() -> datetime:
    return datetime.now(UTC)


def _floor_5m(value: datetime) -> datetime:
    value = value.astimezone(UTC)
    return value.replace(minute=(value.minute // 5) * 5, second=0, microsecond=0)


class NewFeatureRepository:
    def init_schema(self) -> None:
        statements = (
            """
            CREATE TABLE IF NOT EXISTS nf_system_registry (
                sid TEXT NOT NULL,
                system_code TEXT NOT NULL,
                system_name TEXT NOT NULL,
                system_group TEXT NOT NULL,
                module_name TEXT NOT NULL,
                enabled INTEGER NOT NULL DEFAULT 1,
                updated_at TEXT NOT NULL,
                PRIMARY KEY (sid, system_code, module_name)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS nf_interface_inventory (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sid TEXT NOT NULL,
                interface_name TEXT NOT NULL,
                namespace TEXT NOT NULL,
                source_system TEXT,
                target_system TEXT,
                module_name TEXT NOT NULL,
                sender_component TEXT,
                receiver_component TEXT,
                active INTEGER NOT NULL DEFAULT 1,
                updated_at TEXT NOT NULL,
                UNIQUE (sid, interface_name, namespace)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS nf_message_recent (
                sid TEXT NOT NULL,
                message_id TEXT NOT NULL,
                interface_name TEXT NOT NULL,
                namespace TEXT NOT NULL,
                source_system TEXT,
                target_system TEXT,
                module_name TEXT NOT NULL,
                status TEXT NOT NULL,
                start_time TEXT NOT NULL,
                end_time TEXT,
                duration_ms INTEGER,
                size_bytes INTEGER,
                channel_name TEXT,
                error_text TEXT,
                collected_at TEXT NOT NULL,
                PRIMARY KEY (sid, message_id)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS nf_metric_5m (
                sid TEXT NOT NULL,
                bucket_start TEXT NOT NULL,
                source_system TEXT NOT NULL DEFAULT '',
                target_system TEXT NOT NULL DEFAULT '',
                module_name TEXT NOT NULL,
                interface_name TEXT NOT NULL,
                total_count INTEGER NOT NULL,
                success_count INTEGER NOT NULL,
                error_count INTEGER NOT NULL,
                processing_count INTEGER NOT NULL,
                total_size_bytes INTEGER NOT NULL,
                sized_count INTEGER NOT NULL,
                max_size_bytes INTEGER NOT NULL,
                total_duration_ms INTEGER NOT NULL,
                completed_count INTEGER NOT NULL,
                max_duration_ms INTEGER NOT NULL,
                PRIMARY KEY (sid, bucket_start, source_system, target_system, module_name, interface_name)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS nf_incident_history (
                incident_key TEXT PRIMARY KEY,
                incident_type TEXT NOT NULL,
                sid TEXT NOT NULL,
                message_id TEXT NOT NULL,
                interface_name TEXT NOT NULL,
                module_name TEXT NOT NULL,
                status TEXT NOT NULL,
                first_seen_at TEXT NOT NULL,
                last_seen_at TEXT NOT NULL,
                resolved_at TEXT,
                age_seconds INTEGER,
                size_bytes INTEGER,
                error_signature TEXT,
                error_normalized TEXT,
                detail TEXT
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS nf_collector_checkpoint (
                sid TEXT PRIMARY KEY,
                last_window_end TEXT,
                last_success_at TEXT,
                status TEXT NOT NULL,
                item_count INTEGER NOT NULL DEFAULT 0,
                elapsed_ms INTEGER NOT NULL DEFAULT 0,
                detail TEXT
            )
            """,
            "CREATE INDEX IF NOT EXISTS ix_nf_interface_systems ON nf_interface_inventory(source_system, target_system)",
            "CREATE INDEX IF NOT EXISTS ix_nf_recent_start ON nf_message_recent(start_time)",
            "CREATE INDEX IF NOT EXISTS ix_nf_recent_if_status ON nf_message_recent(interface_name, status)",
            "CREATE INDEX IF NOT EXISTS ix_nf_metric_time ON nf_metric_5m(bucket_start, sid)",
            "CREATE INDEX IF NOT EXISTS ix_nf_incident_time ON nf_incident_history(first_seen_at, incident_type)",
        )
        with feature_connection() as db:
            for statement in statements:
                db.execute(statement)

    def seed_reference_data(self) -> None:
        now = _utc_now().isoformat()
        with feature_connection() as db:
            db.executemany(
                """
                INSERT OR IGNORE INTO nf_system_registry
                (sid, system_code, system_name, system_group, module_name, enabled, updated_at)
                VALUES (?, ?, ?, ?, ?, 1, ?)
                """,
                [(*row, now) for row in SYSTEM_ROWS],
            )
            db.executemany(
                """
                INSERT OR IGNORE INTO nf_interface_inventory
                (sid, interface_name, namespace, source_system, target_system, module_name,
                 sender_component, receiver_component, active, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, 1, ?)
                """,
                [(*row, now) for row in INTERFACE_ROWS],
            )

    def seed_demo_metrics(self) -> None:
        with feature_connection() as db:
            count = db.execute("SELECT COUNT(*) FROM nf_metric_5m").fetchone()[0]
            if count:
                return
            interfaces = _rows(db.execute("SELECT * FROM nf_interface_inventory ORDER BY id"))
            now = _floor_5m(_utc_now())
            values = []
            for interval in range(288):
                bucket = now - timedelta(minutes=5 * interval)
                for index, interface in enumerate(interfaces):
                    wave = 18 + int(11 * (1 + math.sin((interval + index) / 7)))
                    total = wave + (index % 5)
                    error = 1 if (interval + index * 3) % 47 == 0 else 0
                    processing = 1 if (interval + index) % 83 == 0 else 0
                    success = max(0, total - error - processing)
                    average_size = 42_000 + (index * 13_700) + ((interval % 12) * 900)
                    average_duration = 850 + (index * 110) + ((interval % 8) * 75)
                    values.append(
                        (
                            interface["sid"], bucket.isoformat(), interface["source_system"] or "",
                            interface["target_system"] or "", interface["module_name"],
                            interface["interface_name"], total, success, error, processing,
                            average_size * total, total, average_size * 3,
                            average_duration * (success + error), success + error,
                            average_duration * 5,
                        )
                    )
            db.executemany(
                """
                INSERT OR IGNORE INTO nf_metric_5m
                (sid, bucket_start, source_system, target_system, module_name, interface_name,
                 total_count, success_count, error_count, processing_count,
                 total_size_bytes, sized_count, max_size_bytes,
                 total_duration_ms, completed_count, max_duration_ms)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                values,
            )

    def list_registry(self, sid: str | None = None, system_group: str | None = None) -> list[dict[str, Any]]:
        conditions = ["enabled = 1"]
        values: list[Any] = []
        if sid:
            conditions.append("sid IN (?, 'ALL')")
            values.append(sid.upper())
        if system_group:
            conditions.append("system_group = ?")
            values.append(system_group.upper())
        with feature_connection() as db:
            return _rows(db.execute(
                f"SELECT * FROM nf_system_registry WHERE {' AND '.join(conditions)} ORDER BY system_group, module_name",
                values,
            ))

    def upsert_registry(self, payload: dict[str, Any]) -> dict[str, Any]:
        values = (
            str(payload["sid"]).upper(), str(payload["system_code"]).upper(),
            str(payload["system_name"]), str(payload["system_group"]).upper(),
            str(payload["module_name"]).upper(), int(bool(payload.get("enabled", True))),
            _utc_now().isoformat(),
        )
        with feature_connection() as db:
            db.execute(
                """
                INSERT INTO nf_system_registry
                (sid, system_code, system_name, system_group, module_name, enabled, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(sid, system_code, module_name) DO UPDATE SET
                  system_name=excluded.system_name, system_group=excluded.system_group,
                  enabled=excluded.enabled, updated_at=excluded.updated_at
                """,
                values,
            )
        return dict(zip(("sid", "system_code", "system_name", "system_group", "module_name", "enabled", "updated_at"), values))

    def list_interfaces(
        self,
        *,
        sid: str | None = None,
        system_code: str | None = None,
        module: str | None = None,
        query: str | None = None,
        direction: str = "both",
        limit: int = 200,
    ) -> list[dict[str, Any]]:
        conditions = ["active = 1"]
        values: list[Any] = []
        if sid:
            conditions.append("sid = ?")
            values.append(sid.upper())
        if system_code:
            code = system_code.upper()
            if direction == "source":
                conditions.append("source_system = ?")
                values.append(code)
            elif direction == "target":
                conditions.append("target_system = ?")
                values.append(code)
            else:
                conditions.append("(source_system = ? OR target_system = ?)")
                values.extend((code, code))
        if module:
            conditions.append("module_name = ?")
            values.append(module.upper())
        if query:
            conditions.append("(interface_name LIKE ? OR namespace LIKE ?)")
            value = f"%{query}%"
            values.extend((value, value))
        values.append(max(1, min(limit, 2_000)))
        with feature_connection() as db:
            return _rows(db.execute(
                f"SELECT * FROM nf_interface_inventory WHERE {' AND '.join(conditions)} ORDER BY sid, interface_name LIMIT ?",
                values,
            ))

    def system_summary(self, *, sid: str | None = None, system_code: str | None = None) -> list[dict[str, Any]]:
        conditions = ["active = 1"]
        values: list[Any] = []
        if sid:
            conditions.append("sid = ?")
            values.append(sid.upper())
        where = " AND ".join(conditions)
        with feature_connection() as db:
            codes = [row[0] for row in db.execute(
                f"SELECT source_system FROM nf_interface_inventory WHERE {where} UNION SELECT target_system FROM nf_interface_inventory WHERE {where}",
                values + values,
            ) if row[0]]
            if system_code:
                codes = [code for code in codes if code == system_code.upper()]
            result = []
            for code in sorted(set(codes)):
                row = db.execute(
                    f"""
                    SELECT COUNT(*) total_count,
                           SUM(CASE WHEN source_system = ? THEN 1 ELSE 0 END) source_count,
                           SUM(CASE WHEN target_system = ? THEN 1 ELSE 0 END) target_count
                    FROM nf_interface_inventory WHERE {where}
                      AND (source_system = ? OR target_system = ?)
                    """,
                    [code, code] + values + [code, code],
                ).fetchone()
                result.append({"system_code": code, **dict(row)})
            return result

    def topology(self, *, sid: str | None = None, system_code: str | None = None) -> dict[str, Any]:
        interfaces = self.list_interfaces(sid=sid, system_code=system_code, limit=2_000)
        nodes: dict[str, dict[str, Any]] = {}
        edges: dict[tuple[str, str], dict[str, Any]] = {}
        for row in interfaces:
            source, target = row["source_system"], row["target_system"]
            if not source or not target:
                continue
            nodes.setdefault(source, {"id": source, "label": source})
            nodes.setdefault(target, {"id": target, "label": target})
            key = (source, target)
            edge = edges.setdefault(key, {"source": source, "target": target, "interface_count": 0, "interfaces": []})
            edge["interface_count"] += 1
            edge["interfaces"].append(row["interface_name"])
        return {"nodes": list(nodes.values()), "edges": list(edges.values())}

    def checkpoint(self, sid: str) -> dict[str, Any] | None:
        with feature_connection() as db:
            row = db.execute("SELECT * FROM nf_collector_checkpoint WHERE sid = ?", (sid.upper(),)).fetchone()
            return dict(row) if row else None

    def list_checkpoints(self) -> list[dict[str, Any]]:
        with feature_connection() as db:
            return _rows(db.execute("SELECT * FROM nf_collector_checkpoint ORDER BY sid"))

    def save_checkpoint(self, sid: str, **values: Any) -> None:
        with feature_connection() as db:
            db.execute(
                """
                INSERT INTO nf_collector_checkpoint
                (sid, last_window_end, last_success_at, status, item_count, elapsed_ms, detail)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(sid) DO UPDATE SET
                  last_window_end=excluded.last_window_end,
                  last_success_at=excluded.last_success_at,
                  status=excluded.status, item_count=excluded.item_count,
                  elapsed_ms=excluded.elapsed_ms, detail=excluded.detail
                """,
                (
                    sid.upper(), values.get("last_window_end"), values.get("last_success_at"),
                    values.get("status", "UNKNOWN"), values.get("item_count", 0),
                    values.get("elapsed_ms", 0), values.get("detail"),
                ),
            )

    def store_messages(self, messages: Iterable[NormalizedMessage], *, observed_at: datetime, long_running_minutes: int) -> dict[str, int]:
        rows = tuple(messages)
        if not rows:
            return {"upserted": 0, "incidents": 0}
        collected_at = observed_at.isoformat()
        buckets = {(message.sid, _floor_5m(message.start_time).isoformat()) for message in rows}
        incident_count = 0
        with feature_connection() as db:
            db.executemany(
                """
                INSERT INTO nf_message_recent
                (sid, message_id, interface_name, namespace, source_system, target_system,
                 module_name, status, start_time, end_time, duration_ms, size_bytes,
                 channel_name, error_text, collected_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(sid, message_id) DO UPDATE SET
                  status=excluded.status, end_time=excluded.end_time,
                  duration_ms=excluded.duration_ms, size_bytes=excluded.size_bytes,
                  error_text=excluded.error_text, collected_at=excluded.collected_at
                """,
                [
                    (
                        item.sid, item.message_id, item.interface_name, item.namespace,
                        item.source_system, item.target_system, item.module_name, item.status,
                        item.start_time.isoformat(), item.end_time.isoformat() if item.end_time else None,
                        item.duration_ms, item.size_bytes, item.channel_name, item.error_text,
                        collected_at,
                    )
                    for item in rows
                ],
            )
            for item in rows:
                age_seconds = max(0, int((observed_at - item.start_time).total_seconds()))
                if item.status in FINAL_STATUSES:
                    db.execute(
                        """
                        UPDATE nf_incident_history
                        SET resolved_at = COALESCE(resolved_at, ?), last_seen_at = ?, status = ?
                        WHERE incident_key = ?
                        """,
                        (
                            collected_at,
                            collected_at,
                            item.status,
                            f"LONG_RUNNING:{item.sid}:{item.message_id}",
                        ),
                    )
                incident_type = None
                if item.status == "ERROR":
                    incident_type = "ERROR"
                elif item.status not in FINAL_STATUSES and age_seconds >= long_running_minutes * 60:
                    incident_type = "LONG_RUNNING"
                if not incident_type:
                    continue
                signature, normalized = normalize_error(item.error_text) if item.error_text else (None, None)
                key = f"{incident_type}:{item.sid}:{item.message_id}"
                db.execute(
                    """
                    INSERT INTO nf_incident_history
                    (incident_key, incident_type, sid, message_id, interface_name, module_name,
                     status, first_seen_at, last_seen_at, resolved_at, age_seconds, size_bytes,
                     error_signature, error_normalized, detail)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, NULL, ?, ?, ?, ?, ?)
                    ON CONFLICT(incident_key) DO UPDATE SET
                      last_seen_at=excluded.last_seen_at, status=excluded.status,
                      age_seconds=excluded.age_seconds, detail=excluded.detail
                    """,
                    (
                        key, incident_type, item.sid, item.message_id, item.interface_name,
                        item.module_name, item.status, collected_at, collected_at,
                        age_seconds, item.size_bytes, signature, normalized,
                        item.error_text or f"{long_running_minutes}분 이상 처리 중",
                    ),
                )
                incident_count += 1

            for sid, bucket in buckets:
                bucket_end = (datetime.fromisoformat(bucket) + timedelta(minutes=5)).isoformat()
                db.execute("DELETE FROM nf_metric_5m WHERE bucket_start = ? AND sid = ?", (bucket, sid))
                db.execute(
                    """
                    INSERT INTO nf_metric_5m
                    (sid, bucket_start, source_system, target_system, module_name, interface_name,
                     total_count, success_count, error_count, processing_count,
                     total_size_bytes, sized_count, max_size_bytes,
                     total_duration_ms, completed_count, max_duration_ms)
                    SELECT sid, ?, COALESCE(source_system, ''), COALESCE(target_system, ''),
                           module_name, interface_name,
                           COUNT(*),
                           SUM(CASE WHEN status='SUCCESS' THEN 1 ELSE 0 END),
                           SUM(CASE WHEN status='ERROR' THEN 1 ELSE 0 END),
                           SUM(CASE WHEN status='PROCESSING' THEN 1 ELSE 0 END),
                           COALESCE(SUM(size_bytes), 0), COUNT(size_bytes), COALESCE(MAX(size_bytes), 0),
                           COALESCE(SUM(duration_ms), 0), COUNT(duration_ms), COALESCE(MAX(duration_ms), 0)
                    FROM nf_message_recent
                    WHERE sid = ? AND start_time >= ? AND start_time < ?
                    GROUP BY sid, source_system, target_system, module_name, interface_name
                    """,
                    (bucket, sid, bucket, bucket_end),
                )
        return {"upserted": len(rows), "incidents": incident_count}

    def purge_recent(self, older_than: datetime, *, batch_size: int = 10_000) -> int:
        with feature_connection() as db:
            cursor = db.execute(
                "DELETE FROM nf_message_recent WHERE rowid IN (SELECT rowid FROM nf_message_recent WHERE start_time < ? LIMIT ?)",
                (older_than.isoformat(), batch_size),
            )
            return cursor.rowcount

    def dashboard_summary(
        self,
        *,
        sid: str | None,
        system_group: str | None,
        module: str | None,
        hours: int,
    ) -> dict[str, Any]:
        since = (_utc_now() - timedelta(hours=hours)).isoformat()
        conditions = ["bucket_start >= ?"]
        values: list[Any] = [since]
        if sid:
            conditions.append("sid = ?")
            values.append(sid.upper())
        if module:
            conditions.append("module_name = ?")
            values.append(module.upper())
        elif system_group:
            conditions.append("(module_name = ? OR module_name LIKE ?)")
            values.extend((system_group.upper(), f"{system_group.upper()}-%"))
        where = " AND ".join(conditions)
        with feature_connection() as db:
            totals = dict(db.execute(
                f"""
                SELECT COALESCE(SUM(total_count),0) total,
                       COALESCE(SUM(success_count),0) success,
                       COALESCE(SUM(error_count),0) error,
                       COALESCE(SUM(processing_count),0) processing,
                       COALESCE(SUM(total_size_bytes),0) total_size_bytes,
                       COALESCE(SUM(sized_count),0) sized_count,
                       COALESCE(SUM(total_duration_ms),0) total_duration_ms,
                       COALESCE(SUM(completed_count),0) completed_count,
                       COALESCE(MAX(max_size_bytes),0) max_size_bytes,
                       COALESCE(MAX(max_duration_ms),0) max_duration_ms
                FROM nf_metric_5m WHERE {where}
                """,
                values,
            ).fetchone())
            hourly = _rows(db.execute(
                f"""
                SELECT substr(bucket_start,1,13) || ':00:00+00:00' hour,
                       SUM(total_count) total, SUM(success_count) success,
                       SUM(error_count) error, SUM(processing_count) processing
                FROM nf_metric_5m WHERE {where}
                GROUP BY substr(bucket_start,1,13) ORDER BY hour
                """,
                values,
            ))
            module_rows = _rows(db.execute(
                f"""
                SELECT module_name, SUM(total_count) total, SUM(success_count) success,
                       SUM(error_count) error, SUM(processing_count) processing
                FROM nf_metric_5m WHERE {where}
                GROUP BY module_name ORDER BY total DESC
                """,
                values,
            ))
            incident_conditions = ["resolved_at IS NULL"]
            incident_values: list[Any] = []
            if sid:
                incident_conditions.append("sid = ?")
                incident_values.append(sid.upper())
            incidents = dict(db.execute(
                f"""
                SELECT COALESCE(SUM(CASE WHEN incident_type='LONG_RUNNING' THEN 1 ELSE 0 END),0) long_running,
                       COALESCE(SUM(CASE WHEN incident_type='ERROR' THEN 1 ELSE 0 END),0) errors
                FROM nf_incident_history WHERE {' AND '.join(incident_conditions)}
                """,
                incident_values,
            ).fetchone())
        totals["average_size_bytes"] = round(totals["total_size_bytes"] / totals["sized_count"]) if totals["sized_count"] else 0
        totals["average_duration_ms"] = round(totals["total_duration_ms"] / totals["completed_count"]) if totals["completed_count"] else 0
        return {"period_hours": hours, "totals": totals, "hourly": hourly, "modules": module_rows, "open_incidents": incidents}

    def interface_performance(
        self,
        *,
        sid: str | None,
        interface_name: str | None,
        system_code: str | None,
        hours: int,
        limit: int = 200,
    ) -> list[dict[str, Any]]:
        conditions = ["bucket_start >= ?"]
        values: list[Any] = [(_utc_now() - timedelta(hours=hours)).isoformat()]
        if sid:
            conditions.append("sid = ?")
            values.append(sid.upper())
        if interface_name:
            conditions.append("interface_name LIKE ?")
            values.append(f"%{interface_name}%")
        if system_code:
            conditions.append("(source_system = ? OR target_system = ?)")
            values.extend((system_code.upper(), system_code.upper()))
        values.append(max(1, min(limit, 2_000)))
        with feature_connection() as db:
            rows = _rows(db.execute(
                f"""
                SELECT sid, interface_name, source_system, target_system, module_name,
                       SUM(total_count) total, SUM(success_count) success,
                       SUM(error_count) error, SUM(processing_count) processing,
                       SUM(total_size_bytes) total_size_bytes, SUM(sized_count) sized_count,
                       MAX(max_size_bytes) max_size_bytes,
                       SUM(total_duration_ms) total_duration_ms,
                       SUM(completed_count) completed_count, MAX(max_duration_ms) max_duration_ms
                FROM nf_metric_5m WHERE {' AND '.join(conditions)}
                GROUP BY sid, interface_name, source_system, target_system, module_name
                ORDER BY total DESC LIMIT ?
                """,
                values,
            ))
        for row in rows:
            row["average_size_bytes"] = round(row["total_size_bytes"] / row["sized_count"]) if row["sized_count"] else 0
            row["average_duration_ms"] = round(row["total_duration_ms"] / row["completed_count"]) if row["completed_count"] else 0
        return rows

    def hourly_performance(
        self,
        *,
        sid: str | None,
        interface_name: str | None,
        system_code: str | None,
        hours: int,
    ) -> list[dict[str, Any]]:
        conditions = ["bucket_start >= ?"]
        values: list[Any] = [(_utc_now() - timedelta(hours=hours)).isoformat()]
        if sid:
            conditions.append("sid = ?")
            values.append(sid.upper())
        if interface_name:
            conditions.append("interface_name LIKE ?")
            values.append(f"%{interface_name}%")
        if system_code:
            conditions.append("(source_system = ? OR target_system = ?)")
            values.extend((system_code.upper(), system_code.upper()))
        with feature_connection() as db:
            return _rows(db.execute(
                f"""
                SELECT substr(bucket_start,1,13) || ':00:00+00:00' hour,
                       SUM(total_count) total, SUM(success_count) success,
                       SUM(error_count) error, SUM(processing_count) processing,
                       SUM(total_size_bytes) total_size_bytes,
                       SUM(total_duration_ms) total_duration_ms
                FROM nf_metric_5m WHERE {' AND '.join(conditions)}
                GROUP BY substr(bucket_start,1,13) ORDER BY hour
                """,
                values,
            ))

    def incidents(
        self,
        *,
        sid: str | None,
        incident_type: str | None,
        interface_name: str | None,
        resolved: bool | None,
        limit: int,
    ) -> list[dict[str, Any]]:
        conditions = ["1=1"]
        values: list[Any] = []
        if sid:
            conditions.append("sid = ?")
            values.append(sid.upper())
        if incident_type:
            conditions.append("incident_type = ?")
            values.append(incident_type.upper())
        if interface_name:
            conditions.append("interface_name LIKE ?")
            values.append(f"%{interface_name}%")
        if resolved is not None:
            conditions.append("resolved_at IS NOT NULL" if resolved else "resolved_at IS NULL")
        values.append(max(1, min(limit, 2_000)))
        with feature_connection() as db:
            return _rows(db.execute(
                f"SELECT * FROM nf_incident_history WHERE {' AND '.join(conditions)} ORDER BY first_seen_at DESC LIMIT ?",
                values,
            ))

    def error_groups(self, *, sid: str | None, hours: int, limit: int) -> list[dict[str, Any]]:
        since = (_utc_now() - timedelta(hours=hours)).isoformat()
        conditions = ["incident_type='ERROR'", "first_seen_at >= ?"]
        values: list[Any] = [since]
        if sid:
            conditions.append("sid = ?")
            values.append(sid.upper())
        values.append(max(1, min(limit, 500)))
        with feature_connection() as db:
            return _rows(db.execute(
                f"""
                SELECT error_signature, error_normalized, COUNT(*) count,
                       MIN(first_seen_at) first_seen_at, MAX(last_seen_at) last_seen_at,
                       GROUP_CONCAT(DISTINCT interface_name) interfaces
                FROM nf_incident_history WHERE {' AND '.join(conditions)}
                GROUP BY error_signature, error_normalized ORDER BY count DESC LIMIT ?
                """,
                values,
            ))

    def resolve_incident(self, incident_key: str) -> bool:
        with feature_connection() as db:
            cursor = db.execute(
                "UPDATE nf_incident_history SET resolved_at = COALESCE(resolved_at, ?) WHERE incident_key = ?",
                (_utc_now().isoformat(), incident_key),
            )
            return cursor.rowcount > 0
