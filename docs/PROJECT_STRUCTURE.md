# 프로젝트 구조 기준서

이 문서는 내부망에서 파일 위치를 추측하지 않도록 만든 실제 구조 지도다. 현재 코드 트리와 일치한다.

## 전체 구조

```text
po-pulse/
├─ frontend/
│  ├─ app/
│  │  ├─ layout.tsx                 # metadata, 전역 CSS
│  │  ├─ page.tsx                   # PoMonitor 진입
│  │  └─ globals.css                # 현재 디자인의 단일 스타일 기준
│  └─ src/
│     ├─ api/client.ts              # API base URL, JSON fetch
│     ├─ config/navigation.ts       # 메뉴 그룹과 View ID
│     ├─ data/demoData.ts           # 프론트 fallback 전용 데이터
│     ├─ types/monitor.ts            # 공통 View/Channel/HRD 타입
│     └─ components/
│        ├─ PoMonitor.tsx            # 화면 조합과 공통 상태
│        ├─ common/
│        │  ├─ MetricCard.tsx
│        │  └─ StatusPill.tsx
│        └─ views/
│           ├─ HrdView.tsx
│           └─ FeatureView.tsx
├─ backend/
│  └─ app/
│     ├─ main.py                    # FastAPI lifecycle과 router 등록
│     ├─ database.py                # SQLite connection/init
│     ├─ scheduler.py               # APScheduler 작업 등록
│     ├─ oracle_sync.py             # IFS_DEF_INFO_TMP → SQLite Upsert
│     ├─ user_sync.py               # 사내 사용자 → SQLite Upsert 경계
│     ├─ backup_scheduler.py        # 일일 DB 백업과 3일 보관
│     ├─ core/
│     │  ├─ config.py               # 환경변수
│     │  └─ security.py             # JWT
│     ├─ routers/
│     │  ├─ auth.py
│     │  ├─ sap_po.py               # Channel/HRD/Audit API 통합
│     │  ├─ monitoring.py
│     │  ├─ oracle.py
│     │  └─ workspaces.py
│     ├─ services/
│     │  ├─ sap_base.py
│     │  ├─ sap_cc_service.py       # 원본 명세 파일명
│     │  ├─ sap_directory_service.py
│     │  ├─ sap_hrd_service.py
│     │  ├─ sap_hrd_excel_service.py
│     │  ├─ sap_hrd_test_service.py
│     │  ├─ sap_audit_service.py
│     │  ├─ monitoring_service.py
│     │  ├─ oracle_service.py
│     │  └─ workspace_service.py
│     ├─ models/
│     │  ├─ user.py
│     │  └─ oracle_interface.py
│     ├─ repositories/
│     │  ├─ user_repository.py
│     │  ├─ interface_repository.py
│     │  └─ workspace_repository.py
│     ├─ schemas/                    # HTTP body 검증
│     └─ demo/fixtures.py            # DEMO_MODE 전용 fixture
└─ docs/
```

## 원본 명세와의 대응

| 원본 명세 이름 | 현재 실제 위치 | 비고 |
|---|---|---|
| `services/sap_base.py` | `backend/app/services/sap_base.py` | 동일 역할 |
| `services/sap_cc_service.py` | `backend/app/services/sap_cc_service.py` | 파일명 복구 |
| `services/sap_directory_service.py` | 동일 상대 위치 | 복호화 구현 포함 |
| `services/sap_hrd_service.py` | 동일 상대 위치 | live adapter 경계 표시 |
| `services/sap_hrd_excel_service.py` | 동일 상대 위치 | XLSX 구현 |
| `services/sap_hrd_test_service.py` | 동일 상대 위치 | HTTP 전송 경계 |
| `services/sap_audit_service.py` | 동일 상대 위치 | 2단계 조회 구조 |
| `routers/sap_po.py` | `backend/app/routers/sap_po.py` | Channel/HRD/Audit 통합 |
| `oracle_sync.py` | `backend/app/oracle_sync.py` | Oracle 조회·그룹화·Upsert |
| `backup_scheduler.py` | `backend/app/backup_scheduler.py` | SQLite 백업·보관 |

## Demo와 Live 분리 규칙

- 데모 원본 데이터는 오직 `backend/app/demo/fixtures.py`에 둔다.
- 서비스는 `settings.demo_mode`를 진입점에서 한 번 판단한다.
- `DEMO_MODE=false`에서 데모 fixture로 자동 fallback하지 않는다.
- 아직 사내 operation이 없는 live 경로는 `NotImplementedError`로 위치를 명시한다.
- 프론트 fallback은 `frontend/src/data/demoData.ts`에만 둔다.
- live 쓰기 실패를 데모 성공으로 표시하지 않도록 운영 전 UI 분기를 강화한다.

## 사내 코드 삽입 위치

| 필요한 사내 정보 | 수정 위치 |
|---|---|
| 채널 inventory WSDL signature | `SapChannelService._inventory_live()` |
| 채널 START/STOP WSDL signature | `SapChannelService._control_live()` |
| HRD 채널 검색과 `Read()` 정규화 | `SapHrdService._load_live_rows()` |
| HANA 스케줄 SQL | `SapHrdService._schedule_for()` |
| Audit 실제 응답 차이 | `SapAuditService._extract_message_keys()`, `_normalize_logs()` |
| Oracle 추가 컬럼 | `oracle_sync.py`, `InterfaceRepository` |
| 사내 사용자 동기화 | `backend/app/user_sync.py`, `UserRepository` |
| 전 메뉴 JWT 적용 | 각 router 또는 공통 `APIRouter(dependencies=...)` |
