# 운영 Runbook

## 매일 확인

```powershell
Invoke-RestMethod 'http://127.0.0.1:8000/health'
Invoke-RestMethod 'http://127.0.0.1:8000/api/new-features/collector/status'
Invoke-RestMethod 'http://127.0.0.1:8000/api/new-features/incidents?resolved=false&limit=200'
```

확인 기준:

- 모든 SID `status=SUCCESS`
- `last_window_end`가 현재보다 10분 이상 뒤처지지 않음
- `elapsed_ms`가 평소 기준의 2배 이상 증가하지 않음
- 30분 이상 메시지가 업무 담당자에게 전달됨
- Error Group 급증 여부

## Collector 실패

1. Scheduler를 끕니다.

```dotenv
NEW_COLLECTOR_SCHEDULER_ENABLED=false
```

2. Backend를 재시작합니다.
3. `/collector/status`의 `detail`을 확인합니다.
4. SAP PO 자체 Monitor에서 동일 시간대 조회 가능 여부를 확인합니다.
5. 인증/네트워크/WSDL Fault/결과 상한/DB Lock을 구분합니다.
6. 원인 해결 후 해당 SID만 수동 실행합니다.

Watermark는 성공 전진 방식이므로 실패 구간을 자동으로 다시 조회합니다. 임의로 Checkpoint를 수정하지 않습니다.

## 결과 상한 오류

`30초 구간이 page limit에 도달` 오류가 나면:

1. 실제 SOAP Paging Token 지원 여부 확인
2. `NEW_COLLECTOR_PAGE_SIZE`를 PO 승인 범위 안에서 조정
3. Message Status/I/F/SID Filter로 Query 범위 분리
4. 무조건 대형 Result를 한 번에 요청하지 않음

## Dashboard Count가 SAP와 다름

순서대로 비교합니다.

1. 시간대 UTC ↔ KST
2. From/To 경계 포함 여부
3. Status Mapping
4. 동일 Message의 Retry/Version 처리
5. Sender/Receiver 양쪽 Message를 중복 Count했는지
6. 결과 상한/Paging 누락
7. `message_id`가 시스템 전체에서 유일한지, SID와 함께 Key가 필요한지

현재 DB Key는 `(sid, message_id)`입니다.

## 30분 이상 Message

`PROCESSING` 또는 비최종 상태에서 `observed_at - start_time >= 30분`이면 Incident가 생성됩니다. 해당 I/F 담당자에게 전달하고 SAP Message Monitor에서 Audit Log를 On-demand 조회합니다. Payload는 기본 수집하지 않습니다.

메시지가 완료되면 Long-running Incident의 `resolved_at`이 자동 기록됩니다. 자동 확인이 안 되는 오류는 다음 API로 확인 처리합니다.

```powershell
$key = [uri]::EscapeDataString('ERROR:POP:message-id')
Invoke-RestMethod -Method Patch -Uri "http://127.0.0.1:8000/api/new-features/incidents/$key/resolve"
```

## PO 부하 이상

- Collector Scheduler 즉시 중지
- 최근 수집 SID/시간/Call 수/Split 수 기록
- PO Basis에 Heap/GC/DB/Thread Dump가 아닌 우선 경량 지표 요청
- Audit/Payload 호출이 섞였는지 확인
- Page/Window 확대 전 원인 확인

## DB 용량

Raw 48시간 삭제는 10,000행 Batch입니다. 삭제 속도가 유입을 따라가지 못하면 삭제 반복 Job 또는 일자 Partition으로 변경합니다. Incident Table은 Retention 삭제 대상에 포함하지 않습니다.

## 복구 후 확인

- 누락 시간대 수동 Backfill
- overlap 후 Count 불변
- Watermark 현재화
- Incident 중복 없음
- Dashboard의 시간별 합 = I/F 집계 합
- Backend Test와 Benchmark 재실행

