from __future__ import annotations

from datetime import datetime, timezone

from app.core.config import settings
from app.repositories.interface_repository import InterfaceRepository


def sync_oracle_data_job() -> dict:
    """Synchronize IFS_DEF_INFO_TMP rows into the local application DB.

    The internal implementation should group by req_seq, merge ifs_id values,
    and upsert the resulting records. This boundary keeps the scheduler and
    API independent from the concrete Oracle driver.
    """

    if settings.demo_mode:
        source_rows = [
            {"REQ_SEQ": "DEMO-1", "IFS_ID": "HRD00409"},
            {"REQ_SEQ": "DEMO-1", "IFS_ID": "HRD00410"},
        ]
    else:
        if not all([settings.oracle_dsn, settings.oracle_user, settings.oracle_password]):
            raise ConnectionError("Oracle connection settings are incomplete")
        try:
            import oracledb
        except ImportError as exc:
            raise RuntimeError("Install the optional 'oracle' dependency") from exc
        with oracledb.connect(
            user=settings.oracle_user,
            password=settings.oracle_password,
            dsn=settings.oracle_dsn,
        ) as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT REQ_SEQ, IFS_ID FROM IFS_DEF_INFO_TMP")
                source_rows = [
                    {"REQ_SEQ": str(req_seq), "IFS_ID": str(ifs_id)}
                    for req_seq, ifs_id in cursor
                ]

    grouped: dict[str, set[str]] = {}
    for row in source_rows:
        grouped.setdefault(row["REQ_SEQ"], set()).add(row["IFS_ID"])
    normalized = [
        {"req_seq": req_seq, "ifs_ids": ",".join(sorted(ifs_ids))}
        for req_seq, ifs_ids in grouped.items()
    ]
    count = InterfaceRepository().upsert_many(normalized)
    return {
        "success": True,
        "count": count,
        "synced_at": datetime.now(timezone.utc).isoformat(),
    }
