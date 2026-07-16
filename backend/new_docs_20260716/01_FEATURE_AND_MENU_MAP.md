# 기능·메뉴·코드 배치

## 프론트 메뉴

| 카테고리 | 메뉴 | 화면 파일 | 효과 |
|---|---|---|---|
| NEW MONITORING | 시스템·모듈 현황 | `pages/OperationsDashboardPage.tsx` | ERP/GMDM/POP/PMP/PEP/PDP 건수와 시간별 추이 |
| NEW MONITORING | 성능·트랜잭션 | `pages/PerformanceAnalysisPage.tsx` | 특정 I/F의 크기·처리시간·오류 분석 |
| NEW MONITORING | 위험 메시지 이력 | `pages/IncidentHistoryPage.tsx` | 오류와 30분 이상 메시지 영구 이력 |
| NEW MONITORING | 수집기 상태 | `pages/CollectorStatusPage.tsx` | SID별 Watermark, 건수, 소요시간, 수동 수집 |
| INTERFACE | 시스템 I/F 현황 | `pages/NamespaceInventoryPage.tsx` | 시스템 코드의 전체/송신/수신 I/F 수 |
| INTERFACE | 시스템 연결 관계 | `pages/SystemTopologyPage.tsx` | Source → Target 연결과 I/F 목록 |

기존 `통합 현황`, 채널, HRD, 메시지, Audit, Oracle, Workspace, 설정 메뉴는 유지했습니다.

## 백엔드 기능 배치

```text
NEW_Features_20260716/
├── router.py                       # main에 한 번 연결하는 집합 Router
├── bootstrap.py                    # Schema 및 기준 데이터 초기화
├── repository.py                   # 현재 SQLite 저장 구현
├── namespace_parser.py
├── error_signature.py
├── system_registry/
├── namespace_inventory/
├── interface_inventory/
├── system_topology/
├── message_collector/
├── monitoring_dashboard/
├── performance_analysis/
├── incident_history/
├── error_analysis/
└── channel_operations/
```

외부 연결 코드는 기능 폴더에 섞지 않았습니다.

```text
new_integrations_20260716/
├── message_contract.py       # SAP 응답을 변환한 공통 Message 모델
├── demo_message_source.py    # 공개 사이트/테스트용 결정적 데이터
├── sap_message_source.py     # 실제 WSDL 매핑 교체 지점
└── factory.py                # DEMO_MODE에 따른 선택
```

공통 기술은 다음 위치에 있습니다.

```text
shared_20260716/
├── database.py        # WAL, busy timeout, 짧은 transaction
├── scheduler_lock.py  # SID별 중복 실행 방지
└── response.py        # {success, data, meta} 응답
```

## 호출 흐름

```text
SAP PO SOAP/Servlet/내부 Agent
        ↓ new_integrations_20260716
NormalizedMessage / Directory DTO
        ↓ NEW_Features_20260716
48h Raw + 5분 집계 + 영구 Incident
        ↓ /api/new-features/* REST JSON
frontend/src/NEW_Features_20260716
```

의존 방향은 `NEW_Features → new_integrations → shared`입니다. 외부 어댑터가 화면이나 기능 Router를 import하면 안 됩니다.

