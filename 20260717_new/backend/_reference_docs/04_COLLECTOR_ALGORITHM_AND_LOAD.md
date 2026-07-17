# 5분 Collector 알고리즘과 PO 부하 보호

## 예상량 환산

| 일 메시지 | 시간 평균 | 5분 평균 |
|---:|---:|---:|
| 500,000 | 약 20,833 | 약 1,736 |
| 1,000,000 | 약 41,667 | 약 3,472 |
| 5,000,000 | 약 208,333 | 약 17,361 |

평균만으로 Page Size를 정하면 안 됩니다. 배치 시간대 Peak가 평균의 5~10배일 수 있습니다.

## 현재 알고리즘

1. SID별 `last_window_end`를 읽습니다.
2. 최초 실행은 `now - 5분`, 이후 실행은 `last_window_end - 1분`부터 조회합니다.
3. 최대 100건으로 원천 API를 호출합니다.
4. 응답이 상한에 걸리면 시간 구간을 반으로 나눕니다.
5. 30초 구간까지 나눴는데도 상한이면 저장하지 않고 실패 처리합니다.
6. `(sid, message_id)` Primary Key로 overlap 중복을 Upsert합니다.
7. 영향받은 `(sid, 5분 bucket)`만 Raw에서 다시 집계합니다.
8. 오류/30분 이상 건은 Incident에 Upsert합니다.
9. 48시간이 지난 Raw를 한 번에 최대 10,000건씩 삭제합니다.
10. 모두 성공한 뒤에만 Watermark를 전진시킵니다.

관련 코드: `message_collector/service.py`, `repository.py`, `scheduler_lock.py`.

## 왜 1분 overlap인가

SAP 저장 지연, 네트워크 지연, Collector 실행 오차 때문에 경계 직전 메시지가 다음 검색에서 보일 수 있습니다. Overlap은 누락을 줄이고 Primary Key가 중복을 제거합니다.

## 부하 보호 기본값

```dotenv
NEW_COLLECTOR_WINDOW_MINUTES=5
NEW_COLLECTOR_OVERLAP_MINUTES=1
NEW_COLLECTOR_PAGE_SIZE=100
NEW_COLLECTOR_MIN_SPLIT_SECONDS=30
NEW_MESSAGE_RETENTION_HOURS=48
NEW_LONG_RUNNING_MINUTES=30
NEW_COLLECTOR_SIDS_RAW=POP,PMP,PEP,PDP
```

- Payload를 수집하지 않습니다.
- Audit Log는 목록 수집과 분리해야 합니다.
- POP/PMP/PEP/PDP는 순차 실행합니다.
- DB Lock과 APScheduler `max_instances=1`로 중복 실행을 막습니다.
- Scheduler 기본값은 꺼져 있습니다.
- Timeout/Retry는 실제 SOAP Client에 Connect 5초, Read 20~30초부터 시작하고 429/503/Timeout만 제한적으로 backoff합니다.

## 실 PO 검증 단계

### 단계 1 — 읽기 전용 Probe

- WSDL만 읽습니다.
- Operation/필드를 저장합니다.
- 메시지 데이터 호출은 하지 않습니다.

### 단계 2 — 한 SID, 1분, Page 50

- 업무 저부하 시간에 1회 호출
- PO Java Heap, GC, DB 응답, Adapter Engine 상태 확인
- 응답 XML byte 크기와 서버 응답시간 기록

### 단계 3 — 한 SID, 5분, Page 100

- Peak/평시 각각 3회
- 상한 도달과 분할 횟수 기록
- 5분 주기 내 완료되는지 확인

### 단계 4 — 네 SID 순차

- SID 사이 10~30초 stagger가 필요하면 Scheduler Job을 네 개로 나눔
- 수집시간 합이 5분을 넘으면 SID별 Worker를 무조건 병렬화하지 말고 API Paging/집계 방식을 먼저 최적화

### 단계 5 — Scheduler 활성화

```dotenv
ENABLE_SCHEDULER=true
NEW_COLLECTOR_SCHEDULER_ENABLED=true
```

최소 1일간 실패율, 분할 횟수, 평균/95p 응답시간을 관찰한 뒤 확대합니다.

## 중단 조건

다음 중 하나면 Scheduler를 끄고 원인을 확인합니다.

- PO API 응답시간이 기준 대비 2배 이상 지속
- Java Heap/GC 또는 DB CPU가 수집 시간대에 뚜렷하게 증가
- 30초 구간에서도 결과 상한 도달
- 한 SID 수집이 4분 이상
- Timeout/503가 연속 3회
- 누락/중복률이 Fixture 검증 기준을 벗어남

## 대량 환경의 저장소 판단

500k~1m/day의 Raw 48시간이면 1~2백만 행입니다. SQLite WAL은 단일 서버 Prototype/초기 운영 검증에는 사용할 수 있지만, 다음 조건이면 Oracle/PostgreSQL Repository로 바꾸는 것이 안전합니다.

- 여러 Backend Process/Server가 동시에 쓰기
- Raw 2백만 행 이상에서 복합 검색이 빈번
- HA/Backup/Partition 관리가 필요
- 5m/day Peak가 매우 높아 수집과 화면 조회가 경합

기능 Service와 외부 Adapter는 Repository 교체와 분리되어 있으므로 내부망 LLM은 `NewFeatureRepository`를 Interface로 분리한 뒤 Oracle 구현을 추가하면 됩니다.

