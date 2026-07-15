# API 파라미터 및 응답 계약

## 1. 공통 규칙

- Backend 기본 주소: `http://<backend-host>:8000`
- JSON 요청의 `Content-Type`: `application/json`
- 로그인만 `application/x-www-form-urlencoded`
- 일반 목록 응답은 가능하면 `{ "success": true, "data": ... }` 구조를 유지한다.
- Pydantic 입력 검증 실패는 FastAPI 기본 HTTP `422`를 반환한다.
- 인증 실패는 HTTP `401`을 사용한다.
- 현재 코드와 원본 명세가 다른 부분은 **현재 구현** 항목에 명시한다.

## 2. API 요약

| Method | Path | Router | Service | 현재 상태 |
|---|---|---|---|---|
| GET | `/health` | `main.py` | - | 구현 |
| POST | `/api/auth/login` | `auth.py` | JWT helper | 부분 |
| GET | `/api/auth/me` | `auth.py` | JWT helper | 구현 |
| POST | `/api/auth/change-pw` | `auth.py` | JWT helper | 부분 |
| GET | `/api/monitor/summary` | `monitoring.py` | `MonitoringService` | 데모 |
| GET | `/api/sap-po/channels/inventory` | `sap_po.py` | `SapChannelService` | 부분 |
| GET | `/api/sap-po/channels/detail` | `sap_po.py` | `SapChannelService` | 부분 |
| POST | `/api/sap-po/channels/control` | `sap_po.py` | `SapChannelService` | 데모/실연동 경계 |
| GET | `/api/sap-po/hrd-interfaces` | `sap_po.py` | `SapHrdService` | 부분 |
| GET | `/api/sap-po/hrd-interfaces/excel` | `sap_po.py` | HRD + Excel services | 구현/부분 |
| POST | `/api/sap-po/send-test-message` | `sap_po.py` | `SapHrdTestService` | 부분 |
| GET | `/api/sap-po/audit-logs` | `sap_po.py` | `SapAuditService` | 부분 |
| GET | `/api/oracle/interfaces` | `oracle.py` | `OracleService` | 데모 |
| PUT | `/api/workspaces/{workspace_id}/event` | `workspaces.py` | `WorkspaceService` | 데모 |

## 3. System

### `GET /health`

파라미터 없음.

응답:

```json
{
  "status": "ok",
  "mode": "demo"
}
```

`mode`는 `DEMO_MODE`에 따라 `demo` 또는 `live`이다. 외부 시스템 연결까지 검사하는 deep health check는 아직 아니다.

## 4. Auth

### `POST /api/auth/login`

Content-Type: `application/x-www-form-urlencoded`

| 파라미터 | 위치 | 타입 | 필수 | 설명 |
|---|---|---:|---:|---|
| `username` | form | string | Y | 사용자 ID |
| `password` | form | string | Y | 비밀번호 |

응답:

```json
{
  "access_token": "<JWT>",
  "token_type": "bearer",
  "is_admin": true,
  "first_login": true
}
```

현재 구현:

- `username`이 대소문자 무시 `admin`이면 `ADMIN`, 아니면 `USER`이다.
- `password == "0000"`이면 `first_login=true`이다.
- SQLite `users` 테이블에서 PBKDF2-SHA256 hash를 검증한다.
- 최초 DB 생성 시 내부망 인수 테스트용 `admin / 0000` 계정을 만든다.
- `user_sync.py`는 사내 사용자 원본을 정규화해 role/active를 Upsert하는 연결 경계다.

### `GET /api/auth/me`

Header: `Authorization: Bearer <JWT>`

응답:

```json
{
  "id": 1,
  "name": "admin",
  "role": "ADMIN"
}
```

### `POST /api/auth/change-pw`

Header: `Authorization: Bearer <JWT>`

Body:

```json
{ "new_password": "1234" }
```

| 필드 | 타입 | 검증 |
|---|---|---|
| `new_password` | string | 숫자 정확히 4자리, 정규식 `^\d{4}$` |

검증 후 PBKDF2-SHA256 hash를 SQLite에 저장하고 `first_login=0`으로 변경한다.

## 5. Monitoring

### `GET /api/monitor/summary`

파라미터 없음.

`data` 필드:

| 키 | 타입 | 설명 |
|---|---|---|
| `channels.total` | integer | 전체 채널 수 |
| `channels.running` | integer | 정상 채널 수 |
| `channels.stopped` | integer | 중지 채널 수 |
| `channels.error` | integer | 오류 채널 수 |
| `messages_today` | integer | 오늘 메시지 수 |
| `error_messages` | integer | 오류 메시지 수 |
| `average_latency_ms` | integer | 평균 응답시간(ms) |
| `last_updated` | ISO datetime | UTC 집계 시각 |

데모 모드에서는 `app/demo/fixtures.py`와 고정 집계값을 사용한다. 실모드에는 데모 fallback을 하지 않는다.

## 6. SAP PO Channel

### `GET /api/sap-po/channels/inventory`

| 파라미터 | 위치 | 타입 | 필수 | 설명 |
|---|---|---:|---:|---|
| `sid` | query | string | N | 예: `PMP`, `POQ` |
| `component_id` | query | string | N | 예: `H00164_P` |

원본 명세에서는 `sid`가 필수이지만 현재 구현은 전체 대시보드 조회를 위해 선택값이다.

응답 row:

```json
{
  "id": 1,
  "component_id": "H00164_P",
  "channel_id": "JDBC_Sender_DIST_HRD00409",
  "sid": "PMP",
  "direction": "Sender",
  "status": "Running",
  "latency_ms": 42,
  "url": "jdbc:oracle:thin:@internal-db",
  "user": "HRD_USER"
}
```

실연동 TODO: `SapChannelService.inventory()`에서 실제 CC WSDL operation을 호출하고 위 snake_case 형태로 정규화한다.

### `GET /api/sap-po/channels/detail`

| 파라미터 | 위치 | 타입 | 필수 |
|---|---|---:|---:|
| `sid` | query | string | Y |
| `component_id` | query | string | Y |
| `channel_id` | query | string | Y |

처리 순서:

1. Inventory에서 일치 채널을 찾는다.
2. Directory Service에 `KEY={component_id}/{channel_id}`로 XML을 요청한다.
3. `<dbpassword>`를 추출하고 복호화한다.
4. `password`를 기본 상세 정보에 병합한다.

검색 결과가 없으면 `{"success":false,"data":null}`이다.

### `POST /api/sap-po/channels/control`

Body:

```json
{
  "sid": "PMP",
  "action": "START",
  "channels": [
    {
      "component_id": "H00164_P",
      "channel_id": "JDBC_Sender_DIST_HRD00409"
    }
  ]
}
```

| 필드 | 타입 | 검증 |
|---|---|---|
| `sid` | string | 필수 |
| `action` | string | `START` 또는 `STOP` |
| `channels` | array | 최소 1개 |
| `channels[].component_id` | string | 필수 |
| `channels[].channel_id` | string | 필수 |

응답 `results[]`에는 요청 식별자, `success`, 변경된 `status`가 들어간다. 현재는 메모리 데모 데이터만 변경하므로 실운영 전 SOAP 채널 제어 operation으로 교체해야 한다.

## 7. HRD

### `GET /api/sap-po/hrd-interfaces`

| 파라미터 | 위치 | 타입 | 필수 | 전달 방식 |
|---|---|---:|---:|---|
| `sid` | query | string | Y | `sid=PMP` |
| `company_codes` | query | string[] | N | 같은 키 반복 |
| `table_names` | query | string[] | N | 같은 키 반복 |
| `search_ifid` | query | string | N | 부분 문자열 검색 |

배열 파라미터 예시:

```text
/api/sap-po/hrd-interfaces?sid=PMP&company_codes=1000&company_codes=2000&table_names=MDM_IF_FA
```

프론트 입력은 `1000,2000` 형태지만 `URLSearchParams.append()`로 분리해서 전송한다. 외부 호출자가 `company_codes=1000,2000` 한 개만 보내면 현재 Set 비교가 의도대로 되지 않으므로 같은 키를 반복해야 한다.

필터 규칙:

1. SQL의 첫 `FROM` 뒤 테이블명을 정규식으로 추출한다.
2. `COMPANY_CO IN (...)` 값을 문자열 목록으로 추출한다.
3. `search_ifid`는 대표 `if_id`, `dist_if_id`, 하위 `dist_detail[].if_id`에서 부분 검색한다.
4. `table_names`는 대소문자 무시 완전 일치한다.
5. `company_codes`는 부분 포함이 아니라 **Set 완전 일치**한다.
6. 채널명의 `Receiver`를 `Sender`로 바꿔 HANA 스케줄을 결합한다.

응답 row:

```json
{
  "if_id": "HRD00409",
  "dist_if_id": "JDBC4_Receiver_DIST_HRD00409",
  "table_name": "MDM_IF_FA",
  "batch_tm": "02:00",
  "company_cd": ["1000", "2000", "3000"],
  "dist_cnt": 2,
  "dist_detail": [
    { "if_id": "HRD20042", "use_yn": "Y" }
  ],
  "match_type": "EXTERNAL",
  "sid": "PMP"
}
```

### `GET /api/sap-po/hrd-interfaces/excel`

Query는 HRD 조회와 동일하다. 응답은 JSON이 아니라 XLSX binary이다.

- Content-Type: `application/vnd.openxmlformats-officedocument.spreadsheetml.sheet`
- 파일명: `hrd_interfaces.xlsx`
- Sheet: `HRD Interfaces`
- 헤더: 파란 배경 `#3972F6`, 흰색 Bold, 가운데 정렬
- 열 너비: 데이터 최대 길이 + 3, 최대 42

### `POST /api/sap-po/send-test-message`

Body:

```json
{
  "if_id": "HRD00409",
  "server": "http://sap-po.internal",
  "sid": "PMP"
}
```

실모드 요청:

```text
POST {server}/HttpAdapter/HttpMessageServlet
Query: interface={if_id}&QoS=EOIO
Content-Type: text/xml
Basic Auth: SAP_PO_USER / SAP_PO_PASSWORD
```

현재 XML은 최소 `<Message><IfId>...</IfId></Message>` 형식이다. 원본 Java 규격의 namespace, receiver, interface 값을 확인해 교체해야 한다.

## 8. Audit

### `GET /api/sap-po/audit-logs`

| 파라미터 | 위치 | 타입 | 필수 | 기본값 |
|---|---|---:|---:|---|
| `message_id` | query | string | Y | - |
| `sid` | query | string | N | `PMP` |

실모드 처리:

1. `getMessagesByIDs(messageIds=[message_id], referenceIds=["0"], correlationIds=["0"])`
2. 중첩 응답을 순회해 `messageKey` 추출
3. 중복 key 제거
4. 각 key에 `getLogEntries(messageKey=key, archive=false, maxResults=1000)` 호출
5. `status`, `time_stamp`, `localized_text` 정규화

PermissionError는 HTTP 401로 바꾼다. 실제 Zeep가 발생시키는 401 예외를 PermissionError로 변환하는 adapter는 추가 검증이 필요하다.

## 9. Oracle

### `GET /api/oracle/interfaces`

| 파라미터 | 위치 | 타입 | 필수 | 설명 |
|---|---|---:|---:|---|
| `if_ids` | query | string | N | 쉼표 구분, 예: `HRD00409,HRD00510` |

없으면 현재 데모 기본값 `HRD00409`를 사용한다.

응답:

```json
{
  "data": [
    { "if_id": "HRD00409", "status": "SYNCED" }
  ],
  "last_sync_time": "2026-07-15T13:00:00+00:00"
}
```

## 10. Workspace

### `PUT /api/workspaces/{workspace_id}/event`

| 파라미터 | 위치 | 타입 | 필수 |
|---|---|---:|---:|
| `workspace_id` | path | integer | Y |
| `transfer_date` | JSON body | ISO datetime 또는 null | N |

Body 예시:

```json
{ "transfer_date": "2026-07-15T20:44:00" }
```

응답:

```json
{
  "id": 1842,
  "status": "TRANSFERRED",
  "transfer_date": "2026-07-15T20:44:00"
}
```

`transfer_date`가 없으면 현재 시각을 넣고 상태는 `READY`이다. 결과는 SQLite `workspace_events`에 Upsert된다.

## 11. API 변경 체크리스트

- URL, HTTP Method, 기존 필드명을 유지했는가?
- Query 배열 전달 방식을 프론트와 맞췄는가?
- 외부 시스템 객체를 JSON 직렬화 가능한 형태로 정규화했는가?
- demo/live 양쪽 경로를 테스트했는가?
- 쓰기 요청 실패 시 화면이 성공으로 오인하지 않는가?
- 보호 API에 Bearer JWT와 역할 검사를 적용했는가?
- FastAPI `/docs`의 schema와 이 문서를 함께 갱신했는가?
