from __future__ import annotations

import base64
import re

import requests

from app.core.config import settings


class SapDirectoryService:
    password_pattern = re.compile(r"<dbpassword>(.*?)</dbpassword>", re.I | re.S)

    def read_channel_xml(self, component_id: str, channel_id: str) -> str:
        if settings.demo_mode:
            return "<Channel><dbpassword></dbpassword></Channel>"
        if not settings.sap_dir_base_url:
            raise ConnectionError("SAP_DIR_BASE_URL is not configured")
        response = requests.get(
            f"{settings.sap_dir_base_url.rstrip('/')}/dir/read/ext",
            params={
                "method": "PLAIN",
                "TYPE": "Channel",
                "KEY": f"{component_id}/{channel_id}",
                "VC": "DIR",
                "UC": "true",
            },
            headers={"Authorization": f"Basic {settings.sap_dir_auth_basic}"},
            timeout=30,
            verify=False,
        )
        response.raise_for_status()
        return response.text

    def extract_and_decrypt_password(self, raw_xml: str) -> str | None:
        match = self.password_pattern.search(raw_xml)
        if not match or not match.group(1).strip():
            return None
        encrypted = match.group(1).strip()
        decoded = base64.b64decode(encrypted)
        xored = bytes(value ^ 0x74 for value in decoded)
        return xored[::-1].decode("utf-8")
