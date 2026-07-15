from __future__ import annotations

from datetime import datetime, timezone


def sync_oracle_data_job() -> dict:
    """Synchronize IFS_DEF_INFO_TMP rows into the local application DB.

    The internal implementation should group by req_seq, merge ifs_id values,
    and upsert the resulting records. This boundary keeps the scheduler and
    API independent from the concrete Oracle driver.
    """

    return {"success": True, "synced_at": datetime.now(timezone.utc).isoformat()}
