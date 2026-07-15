# 프론트엔드 설계 및 확장 가이드

## 1. 디자인 기준

현재 배포된 PO Pulse 화면이 기준 디자인이다. 백엔드 구조를 기존 명세에 맞추더라도 프론트를 과거 형태로 되돌리지 않는다.

핵심 시각 토큰은 `frontend/app/globals.css`의 `:root`에 있다.

| 토큰 | 값 | 용도 |
|---|---|---|
| `--ink` | `#162033` | 기본 글자 |
| `--muted` | `#7d8799` | 보조 글자 |
| `--line` | `#e7ebf1` | 경계선 |
| `--soft` | `#f4f6f9` | 화면 배경 |
| `--blue` | `#3972f6` | 주 동작/선택 |
| `--nav` | `#11192b` | 사이드바 |
| `--green` | `#18a873` | 정상 |
| `--red` | `#e2525d` | 오류 |
| `--amber` | `#e8a526` | 경고/중지 |

레이아웃:

- Desktop sidebar: 236px 고정
- Sticky topbar: 76px
- Content max width: 1480px
- 1050px 이하: 대시보드 컬럼 축소
- 760px 이하: 아이콘 중심 축소 sidebar
- 520px 이하: 카드 1열

## 2. 주요 파일

| 파일 | 책임 |
|---|---|
| `frontend/app/page.tsx` | `PoMonitor` 진입 |
| `frontend/app/layout.tsx` | 한국어 문서, SEO/OG metadata |
| `frontend/app/globals.css` | 전체 디자인 시스템과 반응형 규칙 |
| `frontend/src/components/PoMonitor.tsx` | 화면 조합, 대시보드·채널 상태 |
| `frontend/src/components/common/` | MetricCard, StatusPill |
| `frontend/src/components/views/` | HRD 및 기능 화면 |
| `frontend/src/config/navigation.ts` | 메뉴 그룹과 View ID |
| `frontend/src/data/demoData.ts` | API 장애 시 fallback 데이터 |
| `frontend/src/types/monitor.ts` | 공통 화면 타입 |
| `frontend/src/api/client.ts` | API 주소 결정, JSON fetch |
| `frontend/vite.config.ts` | 개발 중 `/api`, `/health`를 8000 포트로 proxy |

## 3. 메뉴 구조

`View` union과 `navGroups`가 메뉴의 단일 진입점이다.

| 그룹 | View ID | 화면 | 연결 상태 |
|---|---|---|---|
| MONITOR | `overview` | 통합 현황 | summary, inventory 연결 |
| SAP PO | `channels` | 채널 모니터 | inventory, control 연결 |
| SAP PO | `control` | 채널 제어 | control 연결 |
| SAP PO | `messages` | 메시지 추적 | 현재 공통 정적 화면 |
| INTERFACE | `hrd` | HRD 인터페이스 | 조회, 엑셀, 테스트 연결 |
| INTERFACE | `audit` | Audit 로그 | 현재 공통 정적 화면 |
| INTERFACE | `oracle` | Oracle 동기화 | 현재 공통 정적 화면 |
| MANAGEMENT | `workspace` | 워크스페이스 | 현재 공통 정적 화면 |
| MANAGEMENT | `settings` | 연결 설정 | 현재 공통 정적 화면 |

`messages`, `audit`, `oracle`, `workspace`, `settings`는 `FeatureView`의 공통 카드 UI를 사용한다. API가 이미 있는 Audit/Oracle/Workspace부터 전용 컴포넌트로 분리하는 것이 다음 단계다.

## 4. API 주소 결정 규칙

`frontend/src/api/client.ts`의 우선순위:

1. 빌드 환경의 `NEXT_PUBLIC_API_BASE_URL`
2. 브라우저 실행 시 현재 protocol/hostname + `:8000`
3. SSR 시 `http://127.0.0.1:8000`

예:

- Frontend `http://10.0.0.10:3000` → 기본 API `http://10.0.0.10:8000`
- Backend가 별도 서버면 `NEXT_PUBLIC_API_BASE_URL=http://10.0.0.20:8000` 지정

`fetchJson<T>()`는 현재 JSON 요청만 처리한다. 로그인 form-data, 파일 업로드, binary 응답, JWT 자동 첨부는 별도 helper가 필요하다. 엑셀은 `apiUrl()`로 직접 링크한다.

## 5. 현재 API 연결

### 초기 대시보드

마운트 시 병렬 호출:

```text
GET /api/monitor/summary
GET /api/sap-po/channels/inventory
```

둘 중 하나라도 실패하면 `Promise.all` 전체가 실패하고 초기 데모 데이터를 유지한다. 사내 구현에서는 독립 장애 표시가 필요하면 `Promise.allSettled`로 변경한다.

### 채널 시작/중지

1. 선택된 channel id로 대상 row를 찾는다.
2. SID별로 그룹화한다.
3. SID별 `POST /api/sap-po/channels/control`을 병렬 호출한다.
4. 요청 성공 후 화면의 status를 갱신한다.

현재 catch에서도 화면 상태가 변경된다. 이는 데모 UX를 위한 동작이다. `DEMO_MODE=false` 운영에서는 API 실패 시 화면 상태를 변경하지 않도록 분기하는 것을 권장한다.

### HRD 조회

입력 상태:

- `search`: I/F ID 검색어
- `companies`: 사용자가 쉼표로 입력한 법인코드
- `table`: 테이블명

Query 조립:

- `sid=PMP` 고정
- `search_ifid`는 값이 있을 때만 전송
- `companies`를 쉼표로 분리해 `company_codes` 키를 반복
- `table_names`는 현재 한 개만 전송

### HRD 테스트 전송

현재 `server`가 `http://sap-po.internal`로 하드코딩되어 있다. 내부망에서는 다음 중 하나로 교체한다.

1. Backend가 SID로 실제 서버를 선택하고 프론트 요청에서 `server`를 제거
2. 연결 설정 API에서 서버 목록을 받아 선택하도록 구성

보안상 사용자가 임의 URL을 서버에 전달하는 SSRF 위험을 줄이기 위해 1번을 권장한다.

## 6. 새 화면 추가 절차

1. `View` union에 ID 추가
2. `navGroups`의 적절한 카테고리에 메뉴 추가
3. API response TypeScript type 작성
4. 전용 컴포넌트 작성
5. `view === "..."` 분기에 연결
6. loading, empty, error, success 상태 구현
7. 기존 CSS component class 재사용
8. 좁은 화면에서 table overflow와 버튼 touch 영역 확인
9. `FeatureView`의 임시 항목 제거
10. 관련 API와 파라미터를 `docs/API_REFERENCE.md`에 반영

## 7. 인증 연결 권장 설계

현재 화면에는 로그인 route가 없다. 사내 LLM이 구현할 때 권장 흐름:

```text
Login form
  → POST /api/auth/login (form-urlencoded)
  → access token 보관
  → fetchJson Authorization header 자동 첨부
  → GET /api/auth/me
  → first_login=true이면 비밀번호 변경 화면
```

보관 방식은 사내 보안 정책을 따른다. 장기 localStorage 저장보다 HttpOnly cookie 또는 메모리 + 갱신 전략을 우선 검토한다.

## 8. 디자인을 유지하며 기능 추가하는 규칙

- 새 메뉴를 추가해도 sidebar 폭과 그룹 라벨 스타일을 유지한다.
- KPI는 `metric-card`, 일반 내용은 `panel`, 업무 화면은 `workspace-view`를 사용한다.
- 상태값은 `Running`, `Stopped`, `Error`와 `status-pill`을 우선 재사용한다.
- 표는 `data-table` wrapper로 감싸 가로 overflow를 보장한다.
- 중요한 조작은 파란 `primary`, 보조 조작은 흰색 `secondary`를 사용한다.
- 백엔드 필드명을 화면 곳곳에서 직접 변환하지 말고 API adapter 또는 전용 mapper를 둔다.
- 새 기능은 `components/views/`에 추가하고 공통 타입·데이터·메뉴 파일을 분리한 현재 구조를 유지한다.

## 9. 프론트 TODO

- 로그인/로그아웃/첫 비밀번호 변경
- Audit 검색 폼과 로그 타임라인
- Oracle I/F 검색 및 동기화 상태
- Workspace event 편집
- 연결 설정과 deep health check
- 메시지 ID 추적 화면
- JWT 자동 첨부와 401 공통 처리
- 자동 새로고침 interval과 cleanup
- 쓰기 작업의 실제 실패 rollback
- 접근성: focus-visible, table caption, live notice 개선
