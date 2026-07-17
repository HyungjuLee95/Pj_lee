from __future__ import annotations

from dataclasses import dataclass

from app.new_integrations_20260716.message_contract import MessagePage


class LiveContractNotConfigured(RuntimeError):
    pass


@dataclass(slots=True)
class SapAdapterMessageMonitoringSource:
    """실제 PO WSDL을 연결할 때 교체하는 경계.

    PO Support Package마다 operation과 필드가 달라 실제 WSDL/샘플 XML 없이
    임의 호출을 하지 않는다. 내부망에서는 문서의 WSDL probe 결과에 맞춰
    이 클래스의 ``fetch_messages`` 한 곳만 구현하면 상위 기능은 유지된다.
    """

    base_url: str
    username: str
    password: str

    def fetch_messages(self, *, sid, start, end, limit) -> MessagePage:
        raise LiveContractNotConfigured(
            "실제 AdapterMessageMonitoring WSDL 계약이 아직 등록되지 않았습니다. "
            "backend/new_docs_20260716/05_INTERNAL_NETWORK_COPY_GUIDE.md의 "
            "WSDL 확인 절차를 먼저 실행하세요."
        )

