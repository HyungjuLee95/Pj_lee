# Backend 기능별 이식 안내

Backend는 FastAPI Router, Service, Repository, 외부 SAP Adapter를 분리합니다.

## 이식 순서

```text
_shared
→ 01 system registry
→ 02 namespace parser
→ 03 interface inventory
→ 04 topology
→ _external_integrations
→ 05 collector
→ 06 dashboard
→ 07 performance
→ 08 incident
→ 09 error analysis
→ 10 channel operations
→ _integration
→ _tests
```

## 공통 REST Prefix

```text
/api/new-features
```

## 실행 모드

```dotenv
DEMO_MODE=true
```

Demo에서는 결정적인 Sample Message와 기준 데이터를 사용합니다. 실제 SAP 연결은 WSDL Fixture를 확보한 뒤 `_external_integrations/code/sap_message_source.py`만 교체합니다.

