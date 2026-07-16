# 사내 LLM 작업 인수인계서

## 1. 프로젝트 목적

PO Pulse는 SAP PO 운영 업무를 한 화면에서 수행하기 위한 모니터링·운영 콘솔이다. 기존 v6.0 API 명세의 URL과 처리 흐름을 유지하면서, 프론트엔드는 현재 배포된 대시보드 디자인을 기준 화면으로 사용한다.

핵심 방향은 다음과 같다.

- **겉은 현재 PO Pulse UI를 유지한다.**
- **속은 기존 FastAPI 서비스 구조와 SAP PO 업무 흐름을 따른다.**
- 실연동 정보가 없는 기능은 라우터 계약을 유지하고 서비스 계층에 명확한 연결 경계를 둔다.
- `DEMO_MODE=true`에서는 외부 시스템 없이 전체 화면을 확인할 수 있어야 한다.
- 내부망에서는 `DEMO_MODE=false`로 전환하고 사내 WSDL·SQL·계정 정보를 주입한다.

## 2. 고정 기술 환경

| 항목 | 고정값 |
|---|---|
| Python | `3.11.7` |
| React | `19.2.7` |
| NPM | `11.13.0` |
| Node.js | `22.13+` |
| Backend | FastAPI |
| Frontend | Vinext/Vite 기반 React |
| 기본 Backend 포트 | `8000` |
| 기본 Frontend 포트 | `3000` |

버전 변경은 내부망 호환성 검토 없이 수행하지 않는다. 특히 React, NPM, Python 버전은 사용자가 명시한 인수인계 기준이다.

## 3. 저장소 구조와 책임

```text
po-pulse/
├─ frontend/
│  ├─ app/                      # 페이지 진입점, 메타데이터, 전역 CSS
│  ├─ src/api/client.ts         # API Base URL 및 JSON 요청 공통 함수
│  ├─ src/components/          # 조합, 공통 UI, 기능별 views
│  ├─ src/config/              # 메뉴 정의
│  ├─ src/data/                # 프론트 데모 fallback
│  ├─ src/types/               # 화면/API 타입
│  └─ public/                   # OG 이미지 등 정적 자산
├─ backend/
│  ├─ app/main.py               # FastAPI 앱, CORS, 라우터 등록, health
│  ├─ app/core/                 # 환경 설정, JWT
│  ├─ app/routers/sap_po.py     # Channel, HRD, Audit 통합 라우터
│  ├─ app/routers/              # Auth, Monitoring, Oracle, Workspace
│  ├─ app/schemas/              # 입력 검증 모델
│  ├─ app/services/             # 업무 로직과 외부 시스템 연결 경계
│  ├─ app/models/               # User, Oracle interface 모델
│  ├─ app/repositories/         # SQLite persistence
│  ├─ app/oracle_sync.py
│  ├─ app/user_sync.py
│  ├─ app/backup_scheduler.py
│  ├─ app/scheduler.py
│  ├─ app/demo/fixtures.py      # DEMO_MODE 전용 데이터
│  └─ tests/                    # API 및 핵심 알고리즘 테스트
├─ docs/                        # 사내 LLM 인수인계 문서
├─ scripts/export-offline.ps1   # 내부망 반입 ZIP 생성
└─ .env.example                 # 환경변수 템플릿
```

## 4. 수정 시 지켜야 할 설계 규칙

### 4.1 계층 규칙

```text
React 화면
  → frontend/src/api/client.ts
  → FastAPI router
  → Pydantic schema
  → service
  → SAP PO / Directory Service / HANA / Oracle / SQLite
```

- 라우터는 파라미터 수신, 입력 검증, HTTP 응답 형식만 담당한다.
- WSDL operation, SQL, 비밀번호 복호화, 외부 HTTP 호출은 `services/`에 둔다.
- 예약 작업 함수는 원본 명세대로 `oracle_sync.py`, `backup_scheduler.py`에 두고 등록은 `scheduler.py`가 담당한다.
- 사내 구현을 넣을 때 프론트가 사용하는 URL과 응답 키를 임의로 변경하지 않는다.
- 외부 시스템 응답은 서비스에서 정규화한 뒤 프론트에 반환한다. Zeep 객체나 DB row를 그대로 노출하지 않는다.

### 4.2 프론트 디자인 규칙

- 현재 사이드바, 상단바, 카드, 테이블, 상태 색상과 정보 밀도를 기준 디자인으로 유지한다.
- 새 기능은 기존 `workspace-view`, `panel`, `data-table`, `status-pill` 패턴을 재사용한다.
- 백엔드 장애 시 화면 전체가 깨지지 않도록 읽기 화면은 데모 또는 빈 상태로 폴백할 수 있다.
- 시작·중지·전송 등 쓰기 작업은 성공/실패 결과를 사용자에게 명확히 표시한다.
- 실데이터가 필요한 메뉴를 정적 숫자만 표시한 채 완료로 처리하지 않는다.

## 5. 현재 구현 상태

상태 표기:

- `구현`: 현재 코드만으로 해당 기능이 동작함
- `부분`: API와 처리 경계는 있으나 사내 operation/SQL 연결이 필요함
- `데모`: 응답 계약 확인용 데이터만 존재함

| 영역 | 상태 | 현재 동작 | 내부망 후속 작업 |
|---|---|---|---|
| JWT 로그인 | 구현 | SQLite 사용자 인증, 토큰, `/me`, 비밀번호 저장 | 필요 시 사내 사용자 동기화 연결 |
| 모니터 요약 | 데모 | 채널 수, 메시지, 오류, 지연시간 반환 | SAP/로컬 집계 DB 연결 |
| 채널 Inventory | 부분 | 필터와 응답 계약, 데모 채널 반환 | 실제 CC WSDL operation 결과 정규화 |
| 채널 상세 | 부분 | Directory XML 조회와 비밀번호 복호화 | 기본 채널 상세를 실제 SAP 응답으로 교체 |
| 채널 제어 | 데모 | START/STOP 요청 검증, 메모리 상태 변경 | `changeCommunicationChannel` 계열 호출 연결 |
| HRD 조회 | 부분 | SQL 파싱, Set 비교, 검색, 결과 조립 | PO `Read()` 및 HANA 스케줄 SQL 연결 |
| HRD 엑셀 | 구현 | 현재 HRD 결과를 `.xlsx`로 반환 | 필요 시 사내 컬럼/파일명 조정 |
| HRD 테스트 전송 | 부분 | 실모드 HTTP POST 경계 구현 | 실제 interface 파라미터와 XML 규격 확인 |
| Audit | 부분 | 실모드 2단계 WSDL 호출 구조 구현 | 실제 Zeep 응답 구조·30일 조건·401 매핑 검증 |
| Oracle 조회 | 데모 | 쉼표 구분 I/F ID 응답 | 실제 Oracle 조회 SQL 연결 |
| Workspace event | 구현 | SQLite Upsert와 상태 응답 | 필요 시 기존 전송 로직 연결 |
| Oracle 동기화 job | 부분 | Oracle 조회, `req_seq` 그룹화, SQLite Upsert | 사내 컬럼·SQL 검증 |
| 사용자 동기화 job | 부분 | 정규화 사용자 SQLite Upsert | 사내 사용자 source adapter 연결 |
| DB 백업 job | 구현 | 설정 DB 복사, 3일 초과 삭제, scheduler 등록 | 운영 활성화 시간 검증 |

## 6. 외부 시스템별 연결 경계

### SAP PO SOAP/WSDL

- 공통 클래스: `backend/app/services/sap_base.py`
- 인증: `SAP_PO_USER`, `SAP_PO_PASSWORD`
- 주소 조립: SID별 `SAP_PO_SERVER_MAP_JSON`, 없으면 `SAP_PO_BASE_URL` 사용
- SSL: 현재 `verify=False`
- 등록된 서비스 타입: `BS`, `CC`, `MONITOR`
- 사내 후속 작업: 실제 PO 릴리스의 WSDL path와 operation명을 확인한다.

### SAP Directory Service

- 파일: `backend/app/services/sap_directory_service.py`
- 요청: `GET {SAP_DIR_BASE_URL}/dir/read/ext`
- Query: `method=PLAIN`, `TYPE=Channel`, `KEY={component_id}/{channel_id}`, `VC=DIR`, `UC=true`
- 헤더: `Authorization: Basic {SAP_DIR_AUTH_BASIC}`
- 복호화: Base64 Decode → 각 byte XOR `0x74` → byte 역순 → UTF-8 Decode

### HANA

- 현재 접속 환경변수와 결과 결합 위치만 존재한다.
- 채널명 `Receiver`를 `Sender`로 바꾼 값으로 스케줄을 찾는다.
- 실제 연결은 `SapHrdService`에서 repository/adapter를 추가해 구현한다.

### Oracle

- 환경변수: `ORACLE_DSN`, `ORACLE_USER`, `ORACLE_PASSWORD`
- 선택 의존성: `oracledb`
- 목표 테이블: 원본 명세 기준 `IFS_DEF_INFO_TMP`
- 동기화 목표: `req_seq` 그룹화 → `ifs_id` 쉼표 병합 → 로컬 DB Upsert

## 7. 인증 및 보안 현황

- JWT 알고리즘은 `HS256`이다.
- 만료시간은 `ACCESS_TOKEN_MINUTES` 설정값이며 기본 480분이다.
- 현재 Bearer 인증이 코드상 적용된 API는 `/api/auth/me`, `/api/auth/change-pw`이다.
- 원본 명세는 로그인 외 보호 API에 Bearer JWT를 요구한다. 실운영 전 나머지 라우터에도 공통 인증 dependency를 적용해야 한다.
- 운영에서는 `SECRET_KEY`, SAP/DB 계정을 반드시 `.env` 또는 사내 비밀 관리 도구로 주입한다.
- `.env`는 저장소와 인수인계 문서에 실제 값으로 커밋하지 않는다.
- `verify=False`는 사내 인증서 체계를 연결한 뒤 가능한 경우 CA 검증으로 교체한다.

## 8. 권장 후속 작업 순서

SAP PO Directory, CPA Cache, Runtime Channel, Adapter Message Monitoring의 확장 경계와 사내망 구현 순서는 `docs/SAP_PO_EXTENSION_ROADMAP.md`를 먼저 확인한다. CPA Cache는 읽기 전용 Runtime 구성 비교에 사용하며, 패스워드·Payload 원문을 UI/API/로그/일반 DB에 노출하지 않는다.

1. 실제 SAP PO SID별 host/WSDL/operation 목록 확정
2. 사용자 DB 인증과 전 보호 API JWT 적용
3. 채널 Inventory/상세/제어 실연동
4. HRD `Read()` 응답 adapter와 HANA 스케줄 repository 구현
5. Audit 실제 Zeep 응답 fixture로 파서 테스트 추가
6. Oracle 조회·동기화·SQLite Upsert 구현
7. 현재 정적 화면인 메시지/Audit/Oracle/Workspace/설정 메뉴를 API에 연결
8. APScheduler 시작·종료 lifecycle과 장애 로그 추가
9. 내부망 실제 주소로 CORS와 API Base URL 제한
10. 통합 테스트 및 운영 체크리스트 수행

## 9. 사내 LLM용 작업 프롬프트 예시

```text
docs/README.md부터 순서대로 읽고 작업해라.
현재 PO Pulse 디자인은 유지하고, API URL과 JSON 키를 깨지 마라.
데모 로직을 실연동으로 교체할 때 router가 아니라 service 계층을 수정해라.
작업 전 API_REFERENCE.md의 현재 구현 상태와 TODO를 확인해라.
완료 후 DEMO_MODE=true 테스트와 DEMO_MODE=false 연결 실패 처리를 모두 검증해라.
```
