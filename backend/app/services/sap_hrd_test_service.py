from __future__ import annotations

import requests

from app.core.config import settings


class SapHrdTestService:
    def execute_test(self, if_id: str, server: str, sid: str) -> dict:
        xml = f'<?xml version="1.0" encoding="UTF-8"?><Message><IfId>{if_id}</IfId></Message>'
        if settings.demo_mode:
            status_code = 200
        else:
            response = requests.post(
                f"{server.rstrip('/')}/HttpAdapter/HttpMessageServlet",
                params={"interface": if_id, "QoS": "EOIO"},
                data=xml.encode("utf-8"),
                headers={"Content-Type": "text/xml"},
                auth=(settings.sap_po_user, settings.sap_po_password),
                timeout=30,
                verify=False,
            )
            status_code = response.status_code
        return {
            "success": 200 <= status_code < 300,
            "message": f"전송 {'성공' if 200 <= status_code < 300 else '실패'} (Response Code: {status_code})",
            "xml": xml,
            "sid": sid,
        }
