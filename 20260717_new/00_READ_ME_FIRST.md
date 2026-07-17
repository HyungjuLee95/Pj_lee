# 20260717 사내망 이식 패키지

이 폴더는 현재 실행 프로젝트에서 2026-07-16에 추가한 기능을 **기능 단위로 분리한 이식용 스냅샷**입니다. 기존 프로젝트를 대체하는 별도 애플리케이션이 아니라, 사내망 프로젝트의 정확한 위치로 순서대로 복사하기 위한 패키지입니다.

## 가장 먼저 지킬 원칙

1. `20260717_new` 자체에서 Python이나 React를 실행하지 않습니다.
2. 각 기능의 `code` 파일을 README에 적힌 **목적지 경로**로 복사합니다.
3. `_shared`를 먼저, 기능 코드를 다음, `_integration`을 마지막에 반영합니다.
4. 실제 SAP WSDL이 확인되기 전에는 `DEMO_MODE=false`와 Collector Scheduler를 활성화하지 않습니다.
5. 기존 `frontend`, `backend`, HRD, Oracle, Workspace, 채널 기능은 삭제하지 않습니다.
6. 실제 Password, Payload, Authorization Header는 문서·로그·DB·브라우저에 저장하지 않습니다.

## 폴더 구성

```text
20260717_new/
├── 00_READ_ME_FIRST.md
├── 01_MIGRATION_ORDER.md
├── 02_DEPENDENCY_AND_COPY_MAP.md
├── 03_VERIFICATION_CHECKLIST.md
├── frontend/
│   ├── README.md
│   ├── _shared/
│   ├── _integration/
│   ├── 01_monitoring_dashboard/
│   ├── 02_namespace_interface_inventory/
│   ├── 03_system_topology/
│   ├── 04_performance_analysis/
│   ├── 05_incident_error_history/
│   └── 06_collector_status/
└── backend/
    ├── README.md
    ├── _shared/
    ├── _external_integrations/
    ├── _integration/
    ├── 01_system_registry/
    ├── 02_namespace_parser/
    ├── 03_interface_inventory/
    ├── 04_system_topology/
    ├── 05_message_collector/
    ├── 06_monitoring_dashboard/
    ├── 07_performance_analysis/
    ├── 08_incident_history/
    ├── 09_error_analysis/
    ├── 10_channel_operations/
    └── _tests/
```

## 코드 상태

- 내부 REST, SQLite 저장, Demo Collector, React 화면: 구현 및 테스트 완료
- 실제 `AdapterMessageMonitoring` SOAP: WSDL·Fixture 확보 후 연결 필요
- 실제 Directory ICO Query/Read: WSDL·Fixture 확보 후 연결 필요
- ChannelAdminServlet Live 제어: 기존 Demo 경계를 실제 Client로 교체 필요
- CPA Cache: PO 내부 Java Agent가 필요한 후속 기능

상세 이식 순서는 [01_MIGRATION_ORDER.md](01_MIGRATION_ORDER.md)를 따릅니다.

