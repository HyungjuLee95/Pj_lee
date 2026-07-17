# 코드 검증·효율·시간 측정

## 실행한 검증

Backend 전체 Test:

```powershell
cd backend
python -m pytest -q
```

결과:

```text
13 passed
```

검증 내용:

- 기존 Health/Login/HRD/Excel/Workspace API
- 기존 User/Oracle Sync/Backup
- Namespace 마지막 두 코드 판정
- 시스템 Source/Target/Union Count
- Message 중복 Upsert
- Long-running Incident 중복 방지
- 오류 Signature 정규화
- 신규 API Contract
- 수동 Collector 실행

Frontend:

```powershell
npm run lint
npm run build
```

둘 다 성공했습니다. Vinext Production Build의 다섯 Environment가 모두 완료되었습니다.

## 구조 Benchmark

재실행:

```powershell
cd backend
python scripts\benchmark_new_features.py
```

현재 작업 환경 측정치:

```json
{
  "python": "3.12.13",
  "namespace_parse_100k_ms": 190,
  "sqlite_upsert_and_aggregate_100k_ms": 1759,
  "interface_performance_query_100x_ms": 181,
  "stored": {"upserted": 100000, "incidents": 101}
}
```

해석:

- Namespace Parser 100,000회 약 0.19초
- SQLite 100,000 Message Upsert + Bucket 재집계 + Incident 판정 약 1.76초
- I/F 성능 집계 Query 100회 약 0.18초

이 값은 로컬 코드/DB 구조의 상대 검증입니다. SAP PO SOAP 응답시간, 네트워크, PO CPU/Heap/DB 부하는 포함하지 않습니다. 또한 제공된 검증 Runtime은 Python 3.12.13이었으므로 내부망 목표 Python 3.11.7에서 같은 Script를 다시 실행하고 결과를 이 문서 아래에 추가해야 합니다.

## 알고리즘 효율성

| 처리 | 범위 |
|---|---|
| Namespace Parse | 문자열 길이에 선형 |
| Message Upsert | Batch `executemany`, Message 수에 선형 |
| Incident 판정 | Message 수에 선형 |
| Aggregate 재계산 | 영향받은 SID/5분 Bucket만 |
| Retention Delete | 실행당 최대 10,000행 |
| Dashboard | 5분 Aggregate 조회, Raw Full Scan 없음 |

## 아직 측정해야 하는 실환경 값

다음 수치는 실제 PO 없이는 검증할 수 없습니다.

- WSDL Call 평균/95p/최대 응답시간
- 한 Call 응답 XML Size
- 5분당 Call 수와 Split 횟수
- PO Java Heap/GC 변화
- PO DB CPU/Elapsed 변화
- 503/Timeout 비율
- 실제 Message Size/End Time 필드 제공률
- 48시간 Raw의 실제 디스크 사용량

내부망 검증표:

| SID | 기간 | 건수 | Call 수 | Split | Backend ms | PO API ms | Heap 전/후 | 오류 |
|---|---|---:|---:|---:|---:|---:|---|---|
| POP | 1분 |  |  |  |  |  |  |  |
| POP | 5분 |  |  |  |  |  |  |  |
| PMP | 5분 |  |  |  |  |  |  |  |
| PEP | 5분 |  |  |  |  |  |  |  |
| PDP | 5분 |  |  |  |  |  |  |  |

## 품질 Gate

Live 전환 전에 모두 만족해야 합니다.

- Python 3.11.7 전체 Test 성공
- Frontend lint/build 성공
- 성공/오류/진행 XML Fixture Test
- 5분 한 SID 수집이 다음 주기 전에 완료
- 상한 도달 시 누락 없이 분할
- overlap 재수집 후 Count 불변
- Payload/Password가 Log/DB/API에 없음
- 24시간 수집 실패율 기준 합의
- PO Basis가 부하 결과 승인

