# PO Pulse — SAP PO 통합 모니터링

기존 v6.0 API 명세의 구조와 처리 흐름을 유지하면서 모니터링 화면을 추가한 내부망 실행용 프로젝트입니다.

## 고정 환경

- Python `3.11.7`
- React `19.2.7`
- NPM `11.13.0`
- Node.js `22.13+`

## 프로젝트 구조

```text
po-pulse/
├─ frontend/
│  ├─ app/                  # Vinext 진입점과 공통 스타일
│  ├─ src/api/              # FastAPI 호출 계층
│  ├─ src/components/       # 모니터링·채널·HRD 화면
│  ├─ public/
│  └─ package.json
├─ backend/
│  ├─ app/main.py
│  ├─ app/core/             # 환경 설정, JWT
│  ├─ app/routers/          # auth, sap_po, monitoring, oracle, workspaces
│  ├─ app/schemas/          # Request 모델
│  ├─ app/services/         # SAP PO/Directory/HRD/Audit 서비스 계층
│  ├─ app/repositories/     # 사용자, Oracle I/F, Workspace SQLite 계층
│  ├─ app/oracle_sync.py    # Oracle 동기화와 SQLite Upsert
│  ├─ app/backup_scheduler.py
│  ├─ app/scheduler.py
│  ├─ tests/
│  └─ requirements.txt
├─ scripts/export-offline.ps1
├─ install-offline.bat
├─ start-all.bat
└─ .env.example
```

## 복구된 주요 흐름

- 인증: 로그인, 현재 사용자, 4자리 비밀번호 변경
- SAP PO 채널: 목록, 상세, Directory Service 비밀번호 복호화, 일괄 시작/중지
- HRD: 채널/SQL 정보 파싱, 법인코드 Set 비교, 테이블 필터, 하위 I/F 검색, HANA 스케줄 결합
- HRD 엑셀: 파란 헤더·자동 열 너비가 적용된 `.xlsx` 다운로드
- HRD 테스트 메시지: `HttpMessageServlet` 전송 경계
- Audit: `getMessagesByIDs` → `messageKey` → `getLogEntries` 2단계 구조
- Oracle I/F 조회, 워크스페이스 이벤트, Oracle 동기화 작업, DB 백업 작업

실제 SAP PO WSDL의 operation 이름이나 사내 DB SQL은 설치 환경마다 다르므로 서비스 계층의 표시된 경계에 기존 호출문을 넣도록 구성했습니다.

## 개발 실행

### 백엔드

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt
$env:PYTHONPATH="$PWD\backend"
uvicorn app.main:app --app-dir backend --reload --port 8000
```

### 프론트엔드

```powershell
npm ci
npm run dev
```

- 프론트엔드: `http://localhost:3000`
- API 문서: `http://localhost:8000/docs`

## 데모 모드와 실연동

기본값은 `DEMO_MODE=true`입니다. UI와 모든 API를 SAP 접속 없이 확인할 수 있습니다.

실제 내부 시스템에 연결하려면 `.env.example`을 `.env`로 복사하고 다음을 설정합니다.

1. `DEMO_MODE=false`
2. SAP PO / Directory Service 주소와 계정
3. Oracle / HANA 접속정보
4. 운영용 `SECRET_KEY`
5. 허용할 프론트 주소(`CORS_ORIGINS_RAW`)

## 내부망 반입용 ZIP 만들기

외부망 개발 PC에서 Python 3.11.7과 Node.js/NPM을 준비한 뒤 실행합니다.

```powershell
npm run export:offline
```

`release/po-pulse-offline.zip`에 다음이 포함됩니다.

- 빌드된 프론트엔드
- Node.js 패키지(`node_modules`)
- FastAPI 백엔드 소스
- Python 오프라인 설치용 wheels
- 설치 및 실행 배치 파일

내부망에서는 ZIP을 풀고 다음 순서로 실행합니다.

```text
1. install-offline.bat
2. .env 설정
3. start-all.bat
```

Windows와 Python 3.11.7의 비트 수가 외부망과 내부망에서 같아야 wheels와 `node_modules`를 그대로 사용할 수 있습니다.

## 사내 LLM 인수인계 문서

내부망에서 개발자나 사내 LLM이 이어서 구현할 때는 [docs/README.md](./docs/README.md)부터 읽습니다.

- 전체 설계와 현재 구현 상태: `docs/LLM_HANDOFF.md`
- 실제 파일 트리와 원본 구조 대응: `docs/PROJECT_STRUCTURE.md`
- API별 파라미터와 응답 계약: `docs/API_REFERENCE.md`
- 프론트 메뉴·API 연결·디자인 유지 규칙: `docs/FRONTEND_GUIDE.md`
- 내부망 반입·설정·운영 체크리스트: `docs/INTERNAL_NETWORK_RUNBOOK.md`
- 영상에서 옮긴 원본 v6.0 명세: `docs/reference/API_SPEC_V6_VIDEO_TRANSCRIPTION.md`
