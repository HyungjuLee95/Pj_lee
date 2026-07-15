from __future__ import annotations

from app.database import connection


class WorkspaceRepository:
    def init_schema(self) -> None:
        with connection() as db:
            db.execute(
                """
                CREATE TABLE IF NOT EXISTS workspace_events (
                    workspace_id INTEGER PRIMARY KEY,
                    status TEXT NOT NULL,
                    transfer_date TEXT NOT NULL
                )
                """
            )

    def upsert_event(self, workspace_id: int, status: str, transfer_date: str) -> dict:
        with connection() as db:
            db.execute(
                """
                INSERT INTO workspace_events(workspace_id,status,transfer_date) VALUES(?,?,?)
                ON CONFLICT(workspace_id) DO UPDATE SET
                    status=excluded.status, transfer_date=excluded.transfer_date
                """,
                (workspace_id, status, transfer_date),
            )
        return {"id": workspace_id, "status": status, "transfer_date": transfer_date}
