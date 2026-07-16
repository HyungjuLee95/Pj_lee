# NEW Features 20260716 — 먼저 읽기

이 폴더는 신규 SAP PO 모니터링 기능을 사내망으로 옮길 때 사용하는 실행 문서입니다. 기존 기능을 삭제하거나 이름을 바꾸지 않고, 다음 날짜별 루트만 추가했습니다.

```text
frontend/src/NEW_Features_20260716
backend/app/NEW_Features_20260716
backend/app/new_integrations_20260716
backend/app/shared_20260716
backend/new_docs_20260716
```

## 이번 단계의 정확한 완료 범위

바로 실행되고 테스트된 부분:

- Namespace에서 `AA9999` 시스템 코드를 추출하고 마지막 두 코드를 Source/Target으로 판정
- ERP, GMDM, POP, PMP, PEP, PDP 및 모듈 Registry
- 시스템별 송신/수신 I/F 집계와 I/F 검색
- Source → Target 연결 관계
- 5분 Watermark 수집기, 1분 overlap, 결과 상한 도달 시 시간 구간 분할
- 최근 메시지 48시간 보관, 5분 집계, 시간별 집계
- ERP/GMDM/업무 모듈 실행·성공·오류·처리 중 건수
- 특정 I/F의 메시지 크기와 처리시간 분석
- 오류와 30분 이상 메시지 Incident 영구 이력
- 오류 문자열 정규화 후 정확 일치 그룹
- 신규 사이드바 카테고리와 기능별 React 페이지
- Hosted Demo fallback과 내부 Backend API 모드 분리

실 PO의 WSDL/샘플 응답을 받은 후 연결해야 하는 부분:

- `IntegratedConfigurationInService` 또는 7.5용 서비스의 실제 Query/Read SOAP 매핑
- `AdapterMessageMonitoring/basic?wsdl`의 실제 Operation·Request·Response 매핑
- 공개/지원되는 Performance Monitoring Web Service가 실제 PO에 노출되는지 확인
- CPA Cache용 PO 내부 Java Agent
- `ChannelAdminServlet` 실제 Status/Start/Stop 연결

실 WSDL이 없는 상태에서 Operation 이름이나 XML 필드를 추측해 운영 PO를 호출하지 않도록, 라이브 어댑터는 의도적으로 명시적인 오류를 발생시킵니다. 데모 수집기와 라이브 경계는 [sap_message_source.py](../app/new_integrations_20260716/sap_message_source.py)에 분리되어 있습니다.

## 문서 읽는 순서

1. `01_FEATURE_AND_MENU_MAP.md` — 기능과 화면/코드 위치
2. `02_API_REFERENCE.md` — 내부 REST 요청·응답
3. `03_SAP_PO_CALL_CONTRACTS.md` — SOAP, Servlet, CPA Cache 역할
4. `04_COLLECTOR_ALGORITHM_AND_LOAD.md` — 50만~100만 건/일 부하 보호
5. `05_INTERNAL_NETWORK_COPY_GUIDE.md` — 복사·설치·실행 절차
6. `06_DATABASE_AND_RETENTION.md` — 48시간 Raw와 영구 Incident
7. `07_TEST_AND_BENCHMARK.md` — 검증 명령과 현재 측정치
8. `08_INTERNAL_LLM_HANDOFF_PROMPT.md` — 사내 LLM에 그대로 전달할 프롬프트
9. `09_IMPLEMENTATION_STATUS.md` — 완료/실연동 대기 구분
10. `10_OPERATIONS_RUNBOOK.md` — 운영 반영 순서와 장애 시 조치

## 중요한 Host 구분

영상에 나온 `http://10.158.29.89:8000`은 PO Pulse Python Backend이고 `:5173`은 Frontend 개발 서버입니다. 이 주소를 SAP PO Host로 사용하면 안 됩니다. SAP PO 주소는 `.env`의 `SAP_PO_SERVER_MAP_JSON` 또는 실제 WSDL URL로 별도 등록해야 합니다.

