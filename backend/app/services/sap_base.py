from __future__ import annotations

import requests
from requests import Session
from zeep import Client
from zeep.transports import Transport

from app.core.config import settings


class SapBaseService:
    """Common SAP PO session and WSDL client factory."""

    wsdl_paths = {
        "BS": "/CommunicationChannelInService/CommunicationChannelInImplBean?wsdl",
        "CC": "/CommunicationChannelService/CommunicationChannelImplBean?wsdl",
        "MONITOR": "/MessageMonitoring/MessageMonitoringImplBean?wsdl",
    }

    def _set_session(self) -> Session:
        session = requests.Session()
        session.auth = (settings.sap_po_user, settings.sap_po_password)
        session.verify = False
        return session

    def get_client(self, service_type: str, sid: str) -> Client:
        if settings.demo_mode:
            raise RuntimeError("SAP client is not used in demo mode")
        base_url = settings.sap_po_server_map.get(sid.upper(), settings.sap_po_base_url)
        if not base_url:
            raise ConnectionError(f"SAP PO host is not configured for SID {sid}")
        path = self.wsdl_paths[service_type]
        wsdl = f"{base_url.rstrip('/')}:{settings.sap_po_port}{path}"
        return Client(wsdl=wsdl, transport=Transport(session=self._set_session()))
