# 내부망 반입·설치·실행 가이드

## 1. 외부망 준비 PC 조건

- Windows 환경
- Python `3.11.7`
- Node.js `22.13+`
- NPM `11.13.0`
- 외부 Python package index와 NPM registry 접근 가능
- 내부망 PC와 동일한 CPU 아키텍처 및 Python bit 수 권장

버전 확인:

```powershell
py -3.11 --version
npm --version
node --version
```

## 2. 완전 오프라인 ZIP 생성

프로젝트 루트에서:

```powershell
npm ci
npm run export:offline
```

결과: `release/po-pulse-offline.zip`

기본 export에는 다음이 포함된다.

- 소스 및 `docs/`
- 빌드된 `frontend/dist`
- `node_modules`
- Python 3.11용 wheels
- `.env.example`
- 설치/실행 batch 파일

`-SkipNodeModules`, `-SkipPythonWheels`는 export 과정 검증용이다. 실제 폐쇄망 반입본에는 사용하지 않는다.

## 3. 내부망 설치

1. ZIP 압축 해제
2. `install-offline.bat` 실행
3. 생성된 `.env`에 사내 접속정보 입력
4. `start-all.bat` 실행

접속 주소:

- Frontend: `http://<server-ip>:3000`
- Backend Swagger: `http://<server-ip>:8000/docs`
- Health: `http://<server-ip>:8000/health`

Windows Firewall에서 다른 PC의 접속이 필요하면 3000, 8000 포트를 사내 정책에 따라 허용한다.

## 4. 환경변수

| 키 | 필수 조건 | 예시/설명 | 비밀값 |
|---|---|---|---:|
| `NEXT_PUBLIC_API_BASE_URL` | Backend가 다른 host일 때 | `http://10.0.0.20:8000` | N |
| `DEMO_MODE` | 항상 | `true` 또는 `false` | N |
| `SECRET_KEY` | live 필수 | 32 byte 이상 랜덤값 권장 | Y |
| `ALGORITHM` | 항상 | 기본 `HS256` | N |
| `DATABASE_URL` | 로컬 DB 사용 시 | `sqlite:///./po_pulse.db` | 경우에 따라 |
| `BACKUP_DIR` | 백업 사용 시 | `./DB_backup` | N |
| `ENABLE_SCHEDULER` | 예약 작업 사용 시 | 기본 `false` | N |
| `ORACLE_SYNC_MINUTES` | Oracle 동기화 | 기본 `60` | N |
| `USER_SYNC_MINUTES` | 사용자 동기화 | 기본 `60` | N |
| `BACKUP_HOUR` | DB 백업 | 0~23, 기본 `0` | N |
| `CORS_ORIGINS_RAW` | live 필수 | 쉼표 구분 Frontend origin | N |
| `SAP_PO_BASE_URL` | SAP 실연동 | protocol과 host, port 제외 권장 | N |
| `SAP_PO_SERVER_MAP_JSON` | SID별 host가 다를 때 | `{"PMP":"http://host"}` | N |
| `SAP_PO_PORT` | SAP 실연동 | 기본 `50000` | N |
| `SAP_PO_USER` | SAP 실연동 | SAP 계정 | Y |
| `SAP_PO_PASSWORD` | SAP 실연동 | SAP 비밀번호 | Y |
| `SAP_DIR_BASE_URL` | 상세 비밀번호 조회 | Directory Service base URL | N |
| `SAP_DIR_AUTH_BASIC` | 상세 비밀번호 조회 | Basic 뒤에 넣을 Base64 credential | Y |
| `ORACLE_DSN` | Oracle 실연동 | driver DSN | N |
| `ORACLE_USER` | Oracle 실연동 | 계정 | Y |
| `ORACLE_PASSWORD` | Oracle 실연동 | 비밀번호 | Y |
| `HANA_HOST` | HRD schedule 실연동 | host | N |
| `HANA_PORT` | HRD schedule 실연동 | 기본 `30015` | N |
| `HANA_USER` | HRD schedule 실연동 | 계정 | Y |
| `HANA_PASSWORD` | HRD schedule 실연동 | 비밀번호 | Y |

주의: Pydantic 설정은 대소문자를 구분하지 않고 `.env`를 읽지만, 운영 표준은 위 대문자 이름을 사용한다.

## 5. Demo → Live 전환 순서

한 번에 모든 시스템을 켜지 말고 다음 순서로 진행한다.

1. `DEMO_MODE=true`에서 Frontend, Backend, `/docs` 확인
2. 사내 CORS origin과 `SECRET_KEY` 설정
3. SAP PO 계정과 WSDL 연결만 확인
4. Directory Service XML 조회와 복호화 fixture 검증
5. 채널 Inventory/상세 연결
6. 채널 제어는 테스트 SID/채널로 검증 후 운영 허용
7. HRD PO 조회와 HANA 조회를 각각 검증한 뒤 결합
8. Audit message ID 한 건으로 실제 응답 파서 검증
9. Oracle read-only 조회 후 동기화/Upsert 허용
10. 스케줄러와 DB 백업 활성화

## 6. 시작 스크립트 동작

- `install-offline.bat`: `.venv` 생성 → wheels만 사용해 Backend 설치 → `.env` 생성
- `start-backend.bat`: `PYTHONPATH=backend`, Uvicorn `0.0.0.0:8000`
- `start-frontend.bat`: root `node_modules`를 사용해 Vinext `0.0.0.0:3000`
- `start-all.bat`: Backend 실행 후 2초 뒤 Frontend 실행

운영 서비스로 등록할 경우 batch 파일 대신 사내 표준 Windows Service/NSSM/작업 스케줄러 구성을 사용하고 로그 경로와 재시작 정책을 명시한다.

## 7. 인수 테스트

### 기본

- `/health`가 `status=ok`를 반환한다.
- `/docs`에서 모든 API가 보인다.
- Dashboard가 열리고 sidebar 메뉴가 동작한다.
- Backend 중단 시 화면이 데모 또는 오류 상태를 명확히 표시한다.

### Auth

- 로그인 성공/실패
- 만료/변조 token 401
- 4자리 외 비밀번호 422
- 권한 없는 채널 제어 거부

### SAP PO

- SID별 Inventory
- 없는 채널 상세 조회
- Directory XML `<dbpassword>` 누락 처리
- START/STOP 성공, 일부 실패, 전체 실패

### HRD

- I/F ID 대표/하위 검색
- 테이블명 대소문자
- 법인코드 Set 완전 일치
- HANA 스케줄 없음
- Excel 파일 열기와 한글 깨짐
- 테스트 메시지 2xx/4xx/5xx/timeout

### Audit/Oracle/Backup

- messageKey 없음/중복/다건
- SAP 401
- Oracle 연결 끊김과 재시도
- DB 파일 없음
- 백업 생성과 3일 초과 삭제

## 8. 장애 확인 순서

1. `/health`와 Backend console 확인
2. 브라우저 개발자 도구 Network에서 실제 API URL 확인
3. `NEXT_PUBLIC_API_BASE_URL`과 CORS 확인
4. `.env`가 실행 루트에 있는지 확인
5. `DEMO_MODE` 확인
6. SAP WSDL URL을 Backend 서버에서 접근 가능한지 확인
7. Directory Basic credential과 KEY 형식 확인
8. Oracle/HANA driver가 offline package에 포함되었는지 확인
9. 사내 방화벽, DNS, 인증서 확인
10. 비밀값을 제거한 로그와 재현 파라미터를 남긴다.

## 9. 운영상 금지사항

- 실제 계정이나 비밀번호를 Markdown, Git, 화면 데모 데이터에 넣지 않는다.
- 운영 채널에 테스트 START/STOP을 무작위 실행하지 않는다.
- `server` 입력값으로 임의 외부 URL을 허용하지 않는다.
- SAP/DB 원문 예외 전체를 프론트 응답에 노출하지 않는다.
- 원본 UI를 삭제하거나 전면 재작성하기 전에 사용자 승인을 받는다.
