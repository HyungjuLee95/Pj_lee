# Hynix Project Management System API 명세서

- 문서 버전: v6.0 Final
- 작성일: 2026-07-13
- 기술 스택: Python(FastAPI), React.js(Vite), SQLite, Oracle DB, SAP PO(SOAP/HTTP), HANA DB
- 서버 주소: `http://10.158.29.89:8000` (Backend), `:5173` (Frontend)
- 대상: 백엔드 서비스 로직, API(Request/Response), 프론트엔드 컴포넌트 구조, 데이터 흐름

## 1. 프로젝트 개요

SAP PO의 기존 API 한계를 보완하기 위해 Directory Service HTTP API를 연동하고, 채널 검색·비밀번호 복호화·채널 시작/중지·HRD 인터페이스 조회·엑셀 다운로드·Audit 로그·Oracle 연동 및 워크스페이스 상태 전송을 제공한다.

### v6.0 핵심 사항

1. SAP Directory Service 연동
   - 기존 SOAP API에서 비밀번호가 `None`으로 내려오는 한계를 보완한다.
   - Java 로직을 이식해 암호화된 비밀번호를 추출·복호화한다.
   - 복호화 순서: Base64 Decode → XOR `0x74` → 역순 바이트 배치 → UTF-8 Decode.
2. 채널 제어
   - 채널 일괄 시작/중지(`START`/`STOP`) 기능을 제공한다.
3. HRD 기능 고도화
   - 엑셀 다운로드, SQL 파싱 필터링, 법인코드·테이블명·양방향 검색을 제공한다.
4. UI/UX
   - 채널 검색을 최우선으로 배치하고 대시보드·인증 흐름을 개선한다.
5. 안정성
   - DB 자동 백업, Oracle 동기화, Admin 계정 동기화를 수행한다.

## 2. 공통 규칙

### 2.1 인증

- 로그인 외 보호 API는 `Authorization: Bearer <JWT>` 헤더를 사용한다.
- 인증 오류 시 HTTP `401`을 반환한다.
- SAP Directory Service 호출은 `Authorization: Basic <encoded_credentials>`를 사용한다.

### 2.2 기본 응답 형식

```json
{
  "success": true,
  "data": []
}
```

오류 또는 개별 API에 따라 `detail`, `message`, `auth_error`가 추가된다.

## 3. API 한눈에 보기

| 구분 | Method | URL | 기능 |
|---|---|---|---|
| 인증 | POST | `/api/auth/login` | JWT 로그인 |
| 인증 | GET | `/api/auth/me` | 현재 사용자 조회 |
| 인증 | POST | `/api/auth/change-pw` | 비밀번호 변경 |
| SAP PO | GET | `/api/sap-po/channels/detail` | 채널 상세 및 비밀번호 복호화 |
| SAP PO | GET | `/api/sap-po/channels/inventory` | 채널 목록 조회 |
| SAP PO | POST | `/api/sap-po/channels/control` | 채널 일괄 시작/중지 |
| HRD | GET | `/api/sap-po/hrd-interfaces` | HRD 인터페이스 조회 |
| HRD | GET | `/api/sap-po/hrd-interfaces/excel` | HRD 조회 결과 엑셀 다운로드 |
| HRD | POST | `/api/sap-po/send-test-message` | HRD 테스트 메시지 전송 |
| Audit | GET | `/api/sap-po/audit-logs` | Audit 로그 조회 |
| Oracle | GET | `/api/oracle/interfaces` | Oracle I/F 조회 |
| Workspace | PUT | `/api/workspaces/{id}/event` | 워크스페이스 상태 전송 |

## 4. 인증 API

### 4.1 로그인

`POST /api/auth/login`

요청 형식: `application/x-www-form-urlencoded`

| 필드 | 필수 | 설명 |
|---|---:|---|
| `username` | Y | 사용자 ID |
| `password` | Y | 비밀번호 |

응답 예시:

```json
{
  "access_token": "<JWT>",
  "token_type": "bearer",
  "is_admin": true,
  "first_login": false
}
```

### 4.2 현재 사용자 조회

`GET /api/auth/me`

요청 헤더:

```http
Authorization: Bearer <JWT>
```

응답 예시:

```json
{
  "id": 1,
  "name": "USER",
  "role": "ADMIN"
}
```

### 4.3 비밀번호 변경

`POST /api/auth/change-pw`

요청:

```json
{
  "new_password": "1234"
}
```

- 비밀번호는 4자리 숫자를 사용한다.

응답 예시:

```json
{
  "detail": "변경 완료"
}
```

## 5. SAP PO 채널 API

### 5.1 채널 상세 조회 및 비밀번호 복호화

`GET /api/sap-po/channels/detail`

Query:

| 필드 | 필수 | 설명 |
|---|---:|---|
| `sid` | Y | SAP 시스템 ID |
| `component_id` | Y | 컴포넌트 ID |
| `channel_id` | Y | 채널 ID |

응답 예시:

```json
{
  "success": true,
  "data": {
    "ChannelId": "JDBC_Sender_DIST_HRD00409",
    "Url": "jdbc:oracle:thin:@...",
    "User": "HRD_USER",
    "Password": "DECRYPTED_PASSWORD",
    "Direction": "OUTBOUND"
  }
}
```

처리 순서:

1. `SapChannelService`에서 기본 채널 정보를 조회한다.
2. Directory Service HTTP API로 Raw XML을 조회한다.
3. 정규식으로 `dbpassword` 값을 추출한다. 실패 시 오프셋 기반으로 추출한다.
4. Base64 Decode → XOR `0x74` → 역순 바이트 배치 → UTF-8 Decode를 수행한다.
5. 기본 정보의 `Password` 필드를 복호화된 값으로 바꿔 병합한다.

Directory Service 호출 형식:

```http
GET {host}/dir/read/ext?method=PLAIN&TYPE=Channel&KEY={component_id}/{channel_id}&VC=DIR&UC=true
Authorization: Basic <encoded_credentials>
```

### 5.2 채널 목록 조회

`GET /api/sap-po/channels/inventory`

Query:

| 필드 | 필수 | 설명 |
|---|---:|---|
| `sid` | Y | SAP 시스템 ID |
| `component_id` | N | 컴포넌트 ID |

응답 예시:

```json
{
  "success": true,
  "data": [
    {
      "Connection": "...",
      "ChannelId": "..."
    }
  ]
}
```

### 5.3 채널 일괄 시작/중지

`POST /api/sap-po/channels/control`

요청:

```json
{
  "sid": "PMP",
  "action": "START",
  "channels": [
    {
      "component_id": "H00164_P",
      "channel_id": "JDBC_Sender_..."
    }
  ]
}
```

| 필드 | 필수 | 설명 |
|---|---:|---|
| `sid` | Y | SAP 시스템 ID |
| `action` | Y | `START` 또는 `STOP` |
| `channels` | Y | 제어할 채널 배열 |
| `channels[].component_id` | Y | 컴포넌트 ID |
| `channels[].channel_id` | Y | 채널 ID |

처리:

- 요청 배열을 순회하며 각 채널에 SOAP `changeCommunicationChannel` 또는 동등한 제어 API를 호출한다.
- 성공/실패 결과 목록을 반환한다.

응답 예시:

```json
{
  "success": true,
  "results": [
    {
      "component_id": "H00164_P",
      "channel_id": "JDBC_Sender_...",
      "success": true
    }
  ]
}
```

## 6. HRD API

### 6.1 HRD 인터페이스 조회

`GET /api/sap-po/hrd-interfaces`

Query:

| 필드 | 필수 | 설명 |
|---|---:|---|
| `sid` | Y | 시스템 ID(`PMP`, `POQ` 등) |
| `company_codes` | N | 법인코드 목록. 예: `1000,2000` |
| `table_names` | N | 테이블명 목록. 예: `MDM_IF_FA` |
| `search_ifid` | N | 문자인터페이스/양방향 검색어 |

처리 로직:

1. `JDBC4_Receiver_DIST_HRD*` 패턴으로 1차 채널 목록을 조회한다.
2. `Read()` 응답에서 `queryStatement`, `distByChannelInfos` 등을 얻는다.
3. SQL `FROM` 절에서 테이블명을 추출한다.
4. `search_ifid`를 기준으로 법인코드 필터 스킵, 채널명 또는 하위 I/F 목록 일치를 확인한다.
5. `COMPANY_CO IN (...)`과 요청 법인코드를 Set 비교해 완전 일치를 확인한다.
6. HANA DB의 `_get_schedule_from_po_db()`로 채널명 `Receiver → Sender`를 치환해 스케줄을 조회한다.
7. `if_id`, `batch_tm`, `company_cd` 전체 목록 등을 만든다.

응답 예시:

```json
{
  "success": true,
  "data": [
    {
      "if_id": "HRD00409",
      "dist_if_id": "JDBC4_Receiver_DIST_HRD00409",
      "table_name": "MDM_IF_FA",
      "batch_tm": "02:00",
      "company_cd": "1000, 2000, 3000",
      "dist_cnt": 2,
      "dist_detail": [
        {
          "if_id": "HRD20042",
          "use_yn": "Y"
        }
      ],
      "match_type": "EXTERNAL"
    }
  ]
}
```

### 6.2 HRD 엑셀 다운로드

`GET /api/sap-po/hrd-interfaces/excel`

- Query는 HRD 인터페이스 조회와 동일하다.
- 조회 결과를 `openpyxl.Workbook`으로 만들고 헤더 스타일(파란색 배경, 흰색 글씨, Bold), 데이터 행, 자동 열 너비를 적용한다.
- `BytesIO`에 저장한 `.xlsx` 바이너리를 반환한다.

응답:

```http
Content-Type: application/vnd.openxmlformats-officedocument.spreadsheetml.sheet
```

### 6.3 HRD 테스트 메시지 전송

`POST /api/sap-po/send-test-message`

요청:

```json
{
  "if_id": "HRD00409",
  "server": "<server>",
  "sid": "PMP"
}
```

처리 로직:

1. `find_dist_channel()`로 `if_id`에 대응하는 DIST 채널을 찾는다.
2. Java 원본의 `nsoMT_{dist_id}_HQ0164...` 형식으로 XML을 생성한다.
3. `requests.post()`로 SAP `HttpMessageServlet`에 전송한다.

```http
POST {host}/HttpAdapter/HttpMessageServlet?interface=...&QoS=EOIO...
Content-Type: text/xml
```

응답 예시:

```json
{
  "success": true,
  "message": "전송 성공 (Response Code: 200)",
  "xml": "<?xml version=\"1.0\" ..."
}
```

## 7. Audit 로그 API

### 7.1 Audit 로그 조회

`GET /api/sap-po/audit-logs`

Query:

| 필드 | 필수 | 설명 |
|---|---:|---|
| `message_id` | Y | 메시지 ID |
| `sid` | N | 시스템 ID |

처리 로직:

1. `getMessagesByIDs(messageIds=[id], referenceIds=["0"], correlationIds=["0"])`를 호출한다.
2. 중첩 Zeep 응답의 `_value_` → `list` → `AdapterFrameworkData`에서 `messageKey`를 추출한다.
3. `messageKey`가 중복되면 제거한다.
4. 401 발생 시 즉시 중단하고 `auth_error: true`를 반환한다.
5. `getLogEntries(messageKey=key, archive=False, maxResults=1000, olderThan=now-30d)`를 호출한다.
6. `AuditLogEntry` 목록에서 `status`, `time_stamp`, `localized_text`를 추출한다.

응답 예시:

```json
{
  "success": true,
  "data": [
    {
      "audit_status": "SUCCESS",
      "audit_date": "2026-07-13T10:00:00",
      "audit_text": "Message processed successfully",
      "message_id": "AF2C5A80"
    }
  ]
}
```

인증 오류 예시:

```json
{
  "success": false,
  "auth_error": true
}
```

## 8. Oracle 및 Workspace API

### 8.1 Oracle 인터페이스 조회

`GET /api/oracle/interfaces`

- I/F ID를 쉼표로 구분해 조회할 수 있다.

응답 예시:

```json
{
  "data": [
    {
      "if_id": "..."
    }
  ],
  "last_sync_time": "..."
}
```

### 8.2 Workspace 상태 전송

`PUT /api/workspaces/{id}/event`

요청(선택):

```json
{
  "transfer_date": "..."
}
```

응답 예시:

```json
{
  "id": 1,
  "status": "..."
}
```

## 9. 백엔드 서비스 구조

### 9.1 공통 기반 클래스

- 파일: `services/sap_base.py`
- 클래스: `SapBaseService`
- 역할: SAP PO 서버 연결, WSDL URL 생성, HTTP 세션 관리
- 주요 속성:
  - `server_map`: SID별 호스트 매핑
  - `po_user`, `po_password`: 환경 변수에서 읽는 SAP 계정
  - `po_port`: 공통 포트, 기본값 `50000`
- 주요 메서드:
  - `_set_session()`: `requests.Session`, Basic Auth, SSL 검증 무시(`verify=False`)
  - `get_client(service_type, sid)`: `BS`, `CC`, `MONITOR` 등의 WSDL URL을 만들고 `zeep.Client`를 생성한다. 실패 시 `ConnectionError`를 발생시킨다.

### 9.2 채널 서비스

- 파일: `services/sap_cc_service.py`, `services/sap_directory_service.py`
- 클래스: `SapChannelService`, `SapDirectoryService`
- 주요 메서드:
  - `get_channel_details(sid, component_id, channel_id)`
  - `_call_directory_api()`
  - `extract_and_decrypt_password(raw_xml)`

### 9.3 HRD 서비스

- 파일: `services/sap_hrd_service.py`
- 클래스: `SapHrdService(SapBaseService)`
- 메서드: `get_hrd_interface_list(sid, company_codes, table_names, search_ifid)`

### 9.4 HRD 엑셀 서비스

- 파일: `services/sap_hrd_excel_service.py`
- 클래스: `SapHrdExcelService`
- 메서드: `generate_excel(data)`

### 9.5 HRD 테스트 서비스

- 파일: `services/sap_hrd_test_service.py`
- 클래스: `SapHrdTestService`
- 메서드: `execute_test(if_id, server, sid)`

### 9.6 Audit 서비스

- 파일: `services/sap_audit_service.py`
- 클래스: `SapAuditService(SapBaseService)`
- 메서드: `get_audit_log(message_id, sid)`

### 9.7 채널 제어 라우터

- 파일: `routers/sap_po.py`
- 엔드포인트: `POST /api/sap-po/channels/control`

### 9.8 Oracle 동기화 및 백업

- 파일: `oracle_sync.py`, `backup_scheduler.py`
- Oracle 동기화 작업: `sync_oracle_data_job`
  - 주기: 1시간
  - 전체 사용자 조회 → Oracle `IFS_DEF_INFO_TMP` 조회 → `req_seq` 기준 그룹화(`ifs_id` 쉼표 병합) → SQLite Upsert
- DB 백업 작업: `backup_database`
  - 주기: 매일 `00:00`
  - `hynix_db.db` → `DB_backup/hynix_db_backup_YYYYMMDD.db`
  - 3일을 초과한 백업 파일은 삭제한다.

## 10. 데이터 흐름 요약

1. 사용자가 프론트엔드에서 인증한다.
2. 프론트엔드는 Bearer JWT로 백엔드 라우터를 호출한다.
3. 백엔드 서비스는 SAP PO SOAP/WSDL, Directory Service HTTP API, HANA DB, Oracle DB와 통신한다.
4. 채널 상세 조회는 SOAP 기본 정보와 Directory Service의 복호화 비밀번호를 병합한다.
5. HRD 조회는 SAP PO 채널·SQL 정보와 HANA 스케줄 정보를 결합한다.
6. Audit 조회는 메시지 ID → messageKey → 상세 로그의 2단계로 수행한다.
7. Oracle 동기화 결과는 SQLite에 Upsert되고, DB는 매일 백업된다.

## 11. 필수 환경 변수

```dotenv
# Database
DATABASE_URL=sqlite:///./hynix_db.db

# Oracle
ORACLE_HOST=...
ORACLE_PORT=...
ORACLE_SERVICE=...
ORACLE_USERNAME=...
ORACLE_PASSWORD=...

# SAP PO (Directory Service 포함)
SAP_PO_USER=...
SAP_PO_PASSWORD=...
SAP_DIR_AUTH_BASIC=...

# HANA
HANA_HOST=...
HANA_PORT=...
HANA_USER=...
HANA_PASSWORD=...

# Security
SECRET_KEY=...
ALGORITHM=HS256

# Backup
BACKUP_DIR=./ToyProject/V1.0/DB/Backup
```

## 12. 구현·인수인계 체크리스트

- Directory Service API 연동 및 비밀번호 복호화 로직 확인
- SQL 파싱, 법인코드 필터링, 양방향 검색 로직 확인
- HANA DB 스케줄 조회 및 매핑 확인
- Java 이식 파라미터(`referenceIds`, `correlationIds`)와 401·Zeep 예외 처리 확인
- 채널 제어 API 구현 및 화면 버튼 연결 확인
- 엑셀 다운로드의 API·파일명·헤더 스타일 확인
- JWT 인증, 첫 로그인 비밀번호 변경, 401 공통 처리 확인
- SAP PO·Oracle·HANA 환경 변수 설정 확인
- DB 백업 경로, 백업 스케줄, 오래된 파일 삭제 확인
