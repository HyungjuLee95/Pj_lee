from __future__ import annotations

import json
from datetime import datetime, timezone

from app.database import connection


class InterfaceRepository:
    def init_schema(self) -> None:
        with connection() as db:
            db.execute(
                """
                CREATE TABLE IF NOT EXISTS oracle_interfaces (
                    req_seq TEXT PRIMARY KEY,
                    ifs_ids TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    synced_at TEXT NOT NULL
                )
                """
            )

    def upsert_many(self, rows: list[dict]) -> int:
        synced_at = datetime.now(timezone.utc).isoformat()
        with connection() as db:
            db.executemany(
                """
                INSERT INTO oracle_interfaces(req_seq,ifs_ids,payload_json,synced_at)
                VALUES(?,?,?,?)
                ON CONFLICT(req_seq) DO UPDATE SET
                    ifs_ids=excluded.ifs_ids,
                    payload_json=excluded.payload_json,
                    synced_at=excluded.synced_at
                """,
                [
                    (str(row["req_seq"]), row["ifs_ids"], json.dumps(row, ensure_ascii=False), synced_at)
                    for row in rows
                ],
            )
        return len(rows)

    def list_interfaces(self, if_ids: list[str] | None = None) -> list[dict]:
        with connection() as db:
            rows = db.execute(
                "SELECT req_seq,ifs_ids,payload_json,synced_at FROM oracle_interfaces ORDER BY req_seq"
            ).fetchall()
        result = [dict(row) for row in rows]
        if if_ids:
            requested = set(if_ids)
            result = [row for row in result if requested.intersection(row["ifs_ids"].split(","))]
        return result
