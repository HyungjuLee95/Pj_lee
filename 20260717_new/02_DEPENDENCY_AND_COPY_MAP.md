# 의존성 및 복사 경로

## Backend 의존 방향

```text
NEW_Features_20260716
        ↓
new_integrations_20260716
        ↓
shared_20260716
```

역방향 Import를 만들면 안 됩니다.

## Frontend 의존 방향

```text
Page Component
  → api.ts / types.ts / demo.ts / FeatureHeader
  → 기존 fetchJson

PoMonitor
  → NewFeatureRouter
  → 각 Page
```

## 스냅샷 → 실제 목적지

| 스냅샷 | 실제 목적지 |
|---|---|
| `frontend/_shared/code/*` | `frontend/src/NEW_Features_20260716/` |
| `frontend/*/code/*.tsx` | `frontend/src/NEW_Features_20260716/pages/` |
| `frontend/_integration/code/NewFeatureRouter.tsx` | `frontend/src/NEW_Features_20260716/` |
| `frontend/_integration/code/navigation.ts` | `frontend/src/config/navigation.ts` |
| `frontend/_integration/code/monitor.ts` | `frontend/src/types/monitor.ts` |
| `frontend/_integration/code/PoMonitor.tsx` | `frontend/src/components/PoMonitor.tsx` |
| `frontend/_integration/code/globals.css` | `frontend/app/globals.css` |
| `backend/_shared/code/database.py` 등 | `backend/app/shared_20260716/` |
| `backend/_shared/code/repository.py` | `backend/app/NEW_Features_20260716/repository.py` |
| `backend/_external_integrations/code/*` | `backend/app/new_integrations_20260716/` |
| `backend/01~10/code/*` | 동일 기능명의 `backend/app/NEW_Features_20260716/*` |
| `backend/_integration/code/router.py` | `backend/app/NEW_Features_20260716/router.py` |
| `backend/_integration/code/bootstrap.py` | `backend/app/NEW_Features_20260716/bootstrap.py` |
| `backend/_tests/*` | `backend/tests/` |

## 중앙 Repository를 분리하지 않은 이유

현재 검증된 Schema와 Aggregate는 한 Transaction 안에서 동작합니다. 기능별 Repository를 서둘러 잘라내면 다음 문제가 생깁니다.

- Message Upsert와 5분 Aggregate 불일치
- Incident와 Raw의 Commit 시점 차이
- 같은 Table DDL 중복
- 기능별 Connection 설정 불일치

내부망에서 Oracle Repository로 변경할 때는 먼저 `NewFeatureRepository`를 Protocol로 만들고 SQLite/Oracle 구현을 분리합니다. 기능 Router가 SQL을 직접 갖도록 나누지 않습니다.

