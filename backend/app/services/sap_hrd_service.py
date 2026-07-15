from __future__ import annotations

import re

from app.core.config import settings
from app.demo.fixtures import HANA_SCHEDULES, HRD_RAW
from app.services.sap_base import SapBaseService


class SapHrdService(SapBaseService):
    from_pattern = re.compile(r"\bFROM\s+([A-Za-z0-9_.$]+)", re.I)
    company_pattern = re.compile(r"\bCOMPANY_CO\s+IN\s*\(([^)]+)\)", re.I)

    @classmethod
    def parse_query_statement(cls, sql: str) -> tuple[str | None, list[str]]:
        table_match = cls.from_pattern.search(sql)
        company_match = cls.company_pattern.search(sql)
        table_name = table_match.group(1) if table_match else None
        companies = []
        if company_match:
            companies = [part.strip().strip("'\"") for part in company_match.group(1).split(",")]
        return table_name, companies

    def get_hrd_interface_list(
        self,
        sid: str,
        company_codes: list[str],
        table_names: list[str],
        search_ifid: str | None,
    ) -> list[dict]:
        source_rows = HRD_RAW if settings.demo_mode else self._load_live_rows(sid)

        requested_companies = set(company_codes)
        requested_tables = {value.upper() for value in table_names}
        search = (search_ifid or "").lower()
        rows = []

        for raw in source_rows:
            table_name, companies = self.parse_query_statement(raw["query_statement"])
            child_ids = [item["if_id"] for item in raw["dist_detail"]]
            searchable = " ".join([raw["if_id"], raw["dist_if_id"], *child_ids]).lower()
            if search and search not in searchable:
                continue
            if requested_tables and (table_name or "").upper() not in requested_tables:
                continue
            if requested_companies and set(companies) != requested_companies:
                continue

            sender_name = raw["channel_name"].replace("Receiver", "Sender")
            rows.append(
                {
                    "if_id": raw["if_id"],
                    "dist_if_id": raw["dist_if_id"],
                    "table_name": table_name,
                    "batch_tm": self._schedule_for(sender_name),
                    "company_cd": companies,
                    "dist_cnt": len(raw["dist_detail"]),
                    "dist_detail": raw["dist_detail"],
                    "match_type": raw["match_type"],
                    "sid": sid,
                }
            )
        return rows

    def _schedule_for(self, sender_name: str) -> str | None:
        if settings.demo_mode:
            return HANA_SCHEDULES.get(sender_name)
        raise NotImplementedError(
            "Connect the HANA schedule query in SapHrdService._schedule_for()"
        )

    def _load_live_rows(self, sid: str) -> list[dict]:
        self.get_client("CC", sid)
        raise NotImplementedError(
            "Connect JDBC4_Receiver_DIST_HRD* lookup and Read() normalization in sap_hrd_service.py"
        )
