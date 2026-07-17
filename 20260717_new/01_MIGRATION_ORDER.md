# 기능 이식 순서

아래 순서를 바꾸면 Import 오류, 빈 Dashboard 또는 Collector Watermark 오류가 발생할 수 있습니다.

## 0단계 — 원본 보존과 Branch

```powershell
git status
git switch -c feature/po-monitor-20260717
```

기존 수정 파일이 있으면 먼저 별도 Commit 또는 Backup합니다. Python 3.11.7, React 19.2.7, npm 11.13.0을 확인합니다.

## 1단계 — Backend 공통 계층

먼저 `backend/_shared/code`를 다음으로 복사합니다.

```text
backend/app/shared_20260716/
backend/app/NEW_Features_20260716/repository.py
```

이 단계가 제공하는 것:

- SQLite WAL/Busy Timeout
- 공통 `{success,data,meta}` 응답
- SID별 중복 Job Lock
- 신규 Table·Index·Query Repository

아직 `main.py`에는 연결하지 않습니다.

## 2단계 — 기준정보와 Namespace

순서:

1. `backend/01_system_registry`
2. `backend/02_namespace_parser`
3. `backend/03_interface_inventory`
4. `backend/04_system_topology`

이 단계가 끝나면 다음 API를 먼저 검증합니다.

```text
POST /api/new-features/namespaces/parse
GET  /api/new-features/registry/systems
GET  /api/new-features/interfaces
GET  /api/new-features/interfaces/system-summary
GET  /api/new-features/topology
```

## 3단계 — SAP 외부 연동 경계

`backend/_external_integrations/code`를 다음으로 복사합니다.

```text
backend/app/new_integrations_20260716/
```

이 단계에서는 `DEMO_MODE=true`를 유지합니다. 실제 SAP 연결 전 `scripts/probe_sap_wsdl.py`로 WSDL Operation과 입출력을 확인합니다.

## 4단계 — 5분 Collector

`backend/05_message_collector`를 복사합니다.

확인할 기본값:

```dotenv
NEW_COLLECTOR_WINDOW_MINUTES=5
NEW_COLLECTOR_OVERLAP_MINUTES=1
NEW_COLLECTOR_PAGE_SIZE=100
NEW_COLLECTOR_MIN_SPLIT_SECONDS=30
NEW_MESSAGE_RETENTION_HOURS=48
NEW_LONG_RUNNING_MINUTES=30
NEW_COLLECTOR_SIDS_RAW=POP,PMP,PEP,PDP
NEW_COLLECTOR_SCHEDULER_ENABLED=false
```

Scheduler를 켜지 않고 POP 한 개만 수동 호출합니다.

## 5단계 — 집계와 이력 Backend

순서:

1. `backend/06_monitoring_dashboard`
2. `backend/07_performance_analysis`
3. `backend/08_incident_history`
4. `backend/09_error_analysis`
5. `backend/10_channel_operations`

Dashboard는 Raw가 아니라 `nf_metric_5m`을 읽습니다. Incident는 Raw 48시간 삭제와 별도로 영구 보관합니다.

## 6단계 — Backend 통합

마지막에 `backend/_integration/code/router.py`, `bootstrap.py`를 목적지로 복사하고 `current_project_files`와 기존 파일을 비교하여 필요한 Import/호출만 병합합니다.

`main.py` 필수 연결:

```python
from app.NEW_Features_20260716.bootstrap import init_new_features
from app.NEW_Features_20260716.router import router as new_features_router

# lifespan
init_new_features()

# routers
app.include_router(new_features_router)
```

## 7단계 — Backend 테스트

`backend/_tests/test_new_features_20260716.py`를 `backend/tests`로 복사합니다.

```powershell
cd backend
python -m pytest -q
python scripts\benchmark_new_features.py
```

Python 3.11.7에서 반드시 다시 측정합니다.

## 8단계 — Frontend 공통 코드

`frontend/_shared/code`를 먼저 다음 위치로 복사합니다.

```text
frontend/src/NEW_Features_20260716/
```

`api.ts`, `types.ts`, `demo.ts`, 공통 Header가 모든 기능 화면의 선행 조건입니다.

## 9단계 — Frontend 기능 화면

순서:

1. `01_monitoring_dashboard`
2. `02_namespace_interface_inventory`
3. `03_system_topology`
4. `04_performance_analysis`
5. `05_incident_error_history`
6. `06_collector_status`

각 `code/*.tsx`를 `frontend/src/NEW_Features_20260716/pages`로 복사합니다.

## 10단계 — Frontend 통합

`frontend/_integration/code`에서 다음을 반영합니다.

- `NewFeatureRouter.tsx`: 신규 화면 분기
- `navigation.ts`: 사이드바 메뉴
- `monitor.ts`: View Union
- `PoMonitor.tsx`: 신규 Router 호출과 기본 화면
- `globals.css`: 신규 화면 스타일

기존 파일 전체 덮어쓰기보다 Diff 병합을 권장합니다.

## 11단계 — Frontend 검증

```powershell
npm run lint
npm test
npm run build
```

## 12단계 — 실 SAP 연결

1. WSDL Probe
2. 성공/오류/진행 Response Fixture 저장
3. `sap_message_source.py`의 `fetch_messages`만 구현
4. Fixture Parser Test
5. POP 1분 수동 수집
6. POP 5분 수집
7. PMP → PEP → PDP 순차 확대
8. PO CPU/Heap/DB 응답 확인 후 Scheduler 활성화

