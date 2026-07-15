from dataclasses import dataclass


@dataclass(slots=True)
class OracleInterface:
    req_seq: str
    ifs_ids: str
    payload_json: str
    synced_at: str
