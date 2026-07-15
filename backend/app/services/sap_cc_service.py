from __future__ import annotations

from app.core.config import settings
from app.schemas.channel import ChannelControlRequest
from app.demo.fixtures import CHANNELS
from app.services.sap_base import SapBaseService
from app.services.sap_directory_service import SapDirectoryService


class SapChannelService(SapBaseService):
    def inventory(self, sid: str | None, component_id: str | None) -> list[dict]:
        if not settings.demo_mode:
            return self._inventory_live(sid or "PMP", component_id)
        return [
            dict(channel)
            for channel in CHANNELS
            if (not sid or channel["sid"] == sid)
            and (not component_id or channel["component_id"] == component_id)
        ]

    def _inventory_live(self, sid: str, component_id: str | None) -> list[dict]:
        self.get_client("CC", sid)
        raise NotImplementedError(
            "Connect the internal CommunicationChannel inventory operation in sap_cc_service.py"
        )

    def detail(self, sid: str, component_id: str, channel_id: str) -> dict | None:
        channel = next(
            (
                dict(item)
                for item in self.inventory(sid, component_id)
                if item["channel_id"] == channel_id
            ),
            None,
        )
        if channel is None:
            return None
        raw_xml = SapDirectoryService().read_channel_xml(component_id, channel_id)
        password = SapDirectoryService().extract_and_decrypt_password(raw_xml)
        channel["password"] = password or ("DEMO_PASSWORD" if settings.demo_mode else None)
        channel.pop("encrypted_password", None)
        return channel

    def control(self, payload: ChannelControlRequest) -> list[dict]:
        if not settings.demo_mode:
            return self._control_live(payload)
        status = "Running" if payload.action == "START" else "Stopped"
        results = []
        for target in payload.channels:
            matched = False
            for channel in CHANNELS:
                if (
                    channel["sid"] == payload.sid
                    and channel["component_id"] == target.component_id
                    and channel["channel_id"] == target.channel_id
                ):
                    matched = True
                    channel["status"] = status
            results.append({**target.model_dump(), "success": matched, "status": status})
        return results

    def _control_live(self, payload: ChannelControlRequest) -> list[dict]:
        self.get_client("CC", payload.sid)
        raise NotImplementedError(
            "Connect changeCommunicationChannel with the internal WSDL signature in sap_cc_service.py"
        )
