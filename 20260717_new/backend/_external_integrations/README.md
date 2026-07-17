# SAP PO 외부 연동 경계

## 코드

| 파일 | 역할 |
|---|---|
| `code/message_contract.py` | 외부 응답을 변환한 `NormalizedMessage` |
| `code/demo_message_source.py` | 테스트/Hosted Demo Source |
| `code/sap_message_source.py` | 실제 SOAP 연결 교체 지점 |
| `code/factory.py` | `DEMO_MODE`에 따른 Source 선택 |
| `scripts/probe_sap_wsdl.py` | 읽기 전용 WSDL Operation 확인 |
| `scripts/benchmark_new_features.py` | Parser/DB 구조 Benchmark |

목적지:

```text
backend/app/new_integrations_20260716/
backend/scripts/
```

## SAP 메시지 후보 Endpoint

```text
https://<REAL_PO_HOST>:<PORT>/AdapterMessageMonitoring/basic?wsdl
```

영상의 `10.158.29.89:8000`은 Python Backend이며 SAP Host가 아닙니다.

## WSDL Probe

```powershell
$env:SAP_PO_USER='po-monitor-reader'
$env:SAP_PO_PASSWORD='보안 입력값'
python scripts\probe_sap_wsdl.py --wsdl 'https://실제-po-host:50001/AdapterMessageMonitoring/basic?wsdl'
```

## 논리 SOAP Request

실제 Element 이름은 WSDL에 맞춰야 하지만 필요한 조건은 다음입니다.

```json
{
  "from_utc":"2026-07-17T01:00:00Z",
  "to_utc":"2026-07-17T01:05:00Z",
  "statuses":["SUCCESS","ERROR","PROCESSING","CANCELLED"],
  "max_results":100,
  "payload":false,
  "audit_log":false
}
```

## 정규화 Response

```python
MessagePage(
    items=(
        NormalizedMessage(
            sid="POP",
            message_id="...",
            interface_name="IF_POP_ERP_ORDER",
            namespace="http://company/interfaces/HQ1001/HQ0001",
            source_system="HQ1001",
            target_system="HQ0001",
            module_name="POP",
            status="SUCCESS",
            start_time=start_utc,
            end_time=end_utc,
            size_bytes=184320,
            channel_name="CC_POP_ERP_ORDER",
            error_text=None,
        ),
    ),
    capped=False,
)
```

## Live 구현 완료 조건

- 실제 성공/오류/진행 XML Fixture Test
- UTC/KST Test
- Result Cap/Paging 판정
- Message Size/End Time 제공률 확인
- Password/Payload Log 미출력
- Timeout/503 제한 Retry

WSDL 없이 Operation을 추측하지 않습니다.

