# new_integrations_20260716

SAP PO 등 외부 시스템과 기능 코드 사이의 Anti-corruption Layer입니다. 실제 `AdapterMessageMonitoring` WSDL을 확보한 뒤 `sap_message_source.py`의 `fetch_messages`만 구현하고 `NormalizedMessage` 계약은 변경하지 않습니다.

