# 내부 REST API 명세와 복사 가능한 호출 예시

기본 주소는 로컬 개발 기준 `http://127.0.0.1:8000`입니다. 모든 신규 응답은 다음 Envelope를 사용합니다.

```json
{
  "success": true,
  "data": {},
  "meta": {}
}
```

## 1. Namespace 파싱

```http
POST /api/new-features/namespaces/parse
Content-Type: application/json
```

```json
{"namespace":"http://company/interfaces/HQ0001/HQ0164"}
```

```powershell
$body = @{ namespace = 'http://company/interfaces/HQ0001/HQ0164' } | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri 'http://127.0.0.1:8000/api/new-features/namespaces/parse' -ContentType 'application/json' -Body $body
```

응답 핵심:

```json
{
  "source_system": "HQ0001",
  "target_system": "HQ0164",
  "system_codes": ["HQ0001", "HQ0164"],
  "status": "RESOLVED",
  "warning": null
}
```

코드가 3개 이상이면 마지막 두 개를 사용하고 `WARNING`, 한 개면 Source만 정하고 `WARNING`, 없으면 `UNRESOLVED`입니다.

## 2. 시스템·모듈 Registry

조회:

```powershell
Invoke-RestMethod 'http://127.0.0.1:8000/api/new-features/registry/systems?sid=POP&system_group=ERP'
```

등록 또는 수정:

```powershell
$body = @{
  sid = 'POP'
  system_code = 'HQ0001'
  system_name = 'ERP'
  system_group = 'ERP'
  module_name = 'PP'
  enabled = $true
} | ConvertTo-Json
Invoke-RestMethod -Method Put -Uri 'http://127.0.0.1:8000/api/new-features/registry/systems' -ContentType 'application/json' -Body $body
```

`sid=ALL` Registry는 모든 SID에 공통인 ERP/GMDM 모듈에 사용합니다.

## 3. 시스템별 I/F 목록

Parameters:

| 이름 | 필수 | 값 | 설명 |
|---|---:|---|---|
| `sid` | 아니오 | POP/PMP/PEP/PDP | PO 환경 필터 |
| `system_code` | 아니오 | `AA9999` | Namespace 시스템 코드 |
| `module` | 아니오 | ERP-MM 등 | 정확 일치 |
| `q` | 아니오 | 문자열 | I/F명 또는 Namespace 부분 검색 |
| `direction` | 아니오 | source/target/both | 기본 both |
| `limit` | 아니오 | 1~2000 | 기본 200 |

```powershell
Invoke-RestMethod 'http://127.0.0.1:8000/api/new-features/interfaces?system_code=HQ0001&direction=source&limit=200'
```

## 4. 시스템 전체/송신/수신 I/F 수

```powershell
Invoke-RestMethod 'http://127.0.0.1:8000/api/new-features/interfaces/system-summary?system_code=HQ0001'
```

```json
{
  "system_code": "HQ0001",
  "total_count": 9,
  "source_count": 5,
  "target_count": 4
}
```

Source와 Target이 동일한 self-loop I/F가 있더라도 `total_count`는 테이블 행을 한 번만 셉니다.

## 5. 시스템 연결 관계

```powershell
Invoke-RestMethod 'http://127.0.0.1:8000/api/new-features/topology?system_code=HQ0001'
```

응답은 `nodes[]`와 `edges[]`입니다. Edge에는 `source`, `target`, `interface_count`, `interfaces[]`가 들어갑니다.

## 6. 5분 Collector 수동 실행

```http
POST /api/new-features/collector/run
```

```powershell
$body = @{ sids = @('POP') } | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri 'http://127.0.0.1:8000/api/new-features/collector/run' -ContentType 'application/json' -Body $body
```

처음에는 반드시 한 SID만 호출합니다. 응답:

```json
{
  "sid": "POP",
  "window_start": "2026-07-16T01:00:00+00:00",
  "window_end": "2026-07-16T01:05:00+00:00",
  "fetched": 60,
  "upserted": 60,
  "incidents": 2,
  "purged": 0,
  "elapsed_ms": 481
}
```

여러 SID를 보내도 Backend는 순차 실행합니다.

```powershell
$body = @{ sids = @('POP','PMP','PEP','PDP') } | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri 'http://127.0.0.1:8000/api/new-features/collector/run' -ContentType 'application/json' -Body $body
```

## 7. Collector 상태

```powershell
Invoke-RestMethod 'http://127.0.0.1:8000/api/new-features/collector/status'
```

`last_window_end`는 다음 수집 시작점, `last_success_at`은 성공 시각, `elapsed_ms`는 Backend에서 측정한 전체 수집·저장 시간입니다.

## 8. 통합 Dashboard

```powershell
Invoke-RestMethod 'http://127.0.0.1:8000/api/new-features/dashboard/summary?sid=POP&system_group=ERP&hours=24'
```

Parameters: `sid`, `system_group`, `module`, `hours(1~168)`. `module`이 있으면 `system_group`보다 우선합니다.

응답:

```json
{
  "period_hours": 24,
  "totals": {
    "total": 10000,
    "success": 9900,
    "error": 30,
    "processing": 70,
    "average_size_bytes": 184320,
    "max_size_bytes": 2480000,
    "average_duration_ms": 1320,
    "max_duration_ms": 28450
  },
  "hourly": [],
  "modules": [],
  "open_incidents": {"long_running": 2, "errors": 5}
}
```

## 9. 특정 I/F 성능 분석

```powershell
Invoke-RestMethod 'http://127.0.0.1:8000/api/new-features/performance/interfaces?interface_name=IF_ERP&system_code=HQ0001&hours=24'
```

`average_duration_ms`는 `end_time - start_time`이며 Queue와 Retry가 포함될 수 있는 wall-clock 값입니다. 크기는 Payload를 다운로드하지 않고 SAP가 제공한 메타데이터의 byte 수만 저장합니다.

시간별 추이와 일치 I/F를 함께 받을 때:

```powershell
Invoke-RestMethod 'http://127.0.0.1:8000/api/new-features/performance/hourly?interface_name=IF_ERP_GMDM&hours=24'
```

## 10. Incident 이력

```powershell
Invoke-RestMethod 'http://127.0.0.1:8000/api/new-features/incidents?incident_type=LONG_RUNNING&resolved=false&limit=200'
```

지원 필터: `sid`, `incident_type=ERROR|LONG_RUNNING`, `interface_name`, `resolved`, `limit`.

운영자가 확인 처리할 때:

```powershell
$key = [uri]::EscapeDataString('ERROR:POP:message-id')
Invoke-RestMethod -Method Patch -Uri "http://127.0.0.1:8000/api/new-features/incidents/$key/resolve"
```

확인 처리해도 행은 삭제되지 않고 `resolved_at`만 기록됩니다.

## 11. 오류 그룹

```powershell
Invoke-RestMethod 'http://127.0.0.1:8000/api/new-features/errors/groups?sid=PMP&hours=48&limit=100'
```

현재는 URL, UUID, 긴 ID, 숫자를 placeholder로 치환한 뒤 SHA-256 Signature의 정확 일치만 그룹화합니다. 유사도/임베딩은 후속 단계입니다.

## 12. 기존 채널 기능의 연결 상태 확인

```powershell
Invoke-RestMethod 'http://127.0.0.1:8000/api/new-features/channel-operations/capabilities'
```

이 응답은 기존 API의 정확한 경로와 Live 연결 여부를 반환합니다. 기존 채널 API는 다음과 같습니다.

- `GET /api/sap-po/channels/inventory`
- `GET /api/sap-po/channels/detail`
- `POST /api/sap-po/channels/control`

현재 기존 서비스의 Live 부분도 `NotImplementedError` 경계이므로 데모 동작을 실 PO 제어 완료로 판단하면 안 됩니다.

