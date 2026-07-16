# SAP PO 호출 계약 — SOAP, Servlet, CPA Cache 구분

## 기능별 원천 데이터

| 기능 | 실제 원천 | 방식 | 이 단계 상태 |
|---|---|---|---|
| 시스템/모듈 Registry | PO Pulse DB | 내부 REST/DB | 완료 |
| Namespace Parser | Directory에서 받은 Namespace | 순수 Python | 완료 |
| ICO/I/F Inventory | `IntegratedConfiguration*InService` | SOAP Query → Read | Live WSDL 매핑 대기 |
| 채널 정의/속성 | `CommunicationChannelInService` | SOAP Query → Read | 기존 Demo, Live 대기 |
| 메시지 건수/상태/시각/크기 | `AdapterMessageMonitoring/basic?wsdl` | SOAP | Live WSDL 매핑 대기 |
| 시간별 처리량/처리시간 | 수집 메시지의 로컬 집계 | 내부 SQL/REST | 완료 |
| SAP Performance Monitor 수치 | PO에 지원 서비스가 실제 노출될 때만 | 지원된 WSDL | Capability 확인 전 미사용 |
| 채널 Run/Stop/Status | `/AdapterFramework/ChannelAdminServlet` | HTTP Servlet | 기존 Live 대기 |
| Directory ↔ Runtime Cache 비교 | PO 내부 CPA Java API | PO 내부 Agent | 후속 단계 |
| 오류/Long-running History | PO Pulse DB | 내부 SQL/REST | 완료 |

## 1. 실제 WSDL 확인

PO 버전과 Support Package에 따라 Operation/필드가 달라질 수 있습니다. 다음 스크립트는 데이터를 변경하지 않고 WSDL의 Service, Port, Operation, Input, Output만 출력합니다.

```powershell
cd D:\내부경로\hynix-po-monitor\backend
$env:SAP_PO_USER = 'po-monitor-reader'
$env:SAP_PO_PASSWORD = '비밀번호'
py -3.11 scripts\probe_sap_wsdl.py --wsdl 'https://실제-po-host:50001/AdapterMessageMonitoring/basic?wsdl'
```

사내 테스트 인증서 검증이 불가능한 검증 환경에서만 `--insecure`를 붙입니다. 운영에서는 사내 Root CA를 Python trust store에 등록해야 합니다.

Directory WSDL도 같은 방식으로 확인합니다.

```powershell
py -3.11 scripts\probe_sap_wsdl.py --wsdl 'https://실제-po-host:50001/IntegratedConfiguration750InService/IntegratedConfiguration750InImplBean?wsdl'
py -3.11 scripts\probe_sap_wsdl.py --wsdl 'https://실제-po-host:50001/CommunicationChannelInService/CommunicationChannelInImplBean?wsdl'
```

7.5 Endpoint가 없으면 기존 `IntegratedConfigurationInService`를 확인합니다.

## 2. ICO/Interface Inventory

호출 순서:

```text
IntegratedConfiguration Query
  → ICO 식별자 목록
IntegratedConfiguration Read (50~200 ID 단위)
  → Sender/Receiver/Interface/Namespace/Mapping/Channel
Namespace Parser
  → 마지막 두 시스템 코드 Source/Target
nf_interface_inventory Upsert
```

SOAP Transport 기본값:

```http
POST /IntegratedConfigurationInService/IntegratedConfigurationInImplBean
Authorization: Basic <base64>
Content-Type: text/xml; charset=UTF-8
SOAPAction: "http://sap.com/xi/WebService/soap1.1"
```

정확한 Body Element는 위 probe 결과 또는 확보한 WSDL로 Zeep Client를 생성해 사용합니다. 코드에서 최종적으로 필요한 정규화 필드는 다음입니다.

```python
{
    "sid": "POP",
    "interface_name": "IF_ERP_GMDM_MATERIAL",
    "namespace": "http://company/interfaces/HQ0001/HQ0164",
    "source_system": "HQ0001",
    "target_system": "HQ0164",
    "module_name": "ERP-MM",
    "sender_component": "BS_ERP",
    "receiver_component": "BS_GMDM",
}
```

`module_name`은 SAP가 ERP/GMDM 업무 모듈을 항상 직접 주는 필드라고 가정하지 않습니다. Registry Rule로 `system_code`, I/F명 Prefix, Component, Namespace 패턴을 매핑해야 합니다.

## 3. 메시지 Collector

원천 Endpoint 후보:

```text
https://<PO_HOST>:<PORT>/AdapterMessageMonitoring/basic?wsdl
```

논리 Request는 다음 조건을 가져야 합니다. 실제 SOAP Element 이름은 WSDL probe 결과로 치환합니다.

```json
{
  "from_utc": "2026-07-16T01:00:00Z",
  "to_utc": "2026-07-16T01:05:00Z",
  "statuses": ["SUCCESS", "ERROR", "PROCESSING", "CANCELLED"],
  "max_results": 100,
  "attributes": [
    "messageId", "status", "startTime", "endTime",
    "senderComponent", "receiverComponent",
    "interfaceName", "interfaceNamespace",
    "communicationChannel", "messageSize"
  ],
  "payload": false,
  "auditLog": false
}
```

SAP 응답은 [message_contract.py](../app/new_integrations_20260716/message_contract.py)의 아래 모델로 변환합니다.

```python
NormalizedMessage(
    sid="POP",
    message_id="...",
    interface_name="...",
    namespace="...",
    source_system="HQ0001",
    target_system="HQ0164",
    module_name="ERP-MM",
    status="SUCCESS",
    start_time=start_utc,
    end_time=end_utc,
    size_bytes=184320,
    channel_name="CC_...",
    error_text=None,
)
```

실제 연결 파일은 [sap_message_source.py](../app/new_integrations_20260716/sap_message_source.py)입니다. 내부망에서 구현해야 할 메서드는 `fetch_messages(sid, start, end, limit) -> MessagePage` 하나입니다.

반드시 확인할 항목:

1. 시간 필터가 Message 시작/종료/변경 시각 중 무엇인지
2. `max_results` 도달 여부를 응답에서 판별할 수 있는지
3. Paging token 또는 offset이 있는지
4. Communication Channel과 Message Size가 실제 응답에 포함되는지
5. 처리 중 메시지가 다음 window에서도 다시 검색되는지
6. 시간대가 UTC인지 PO Local Time인지

응답이 일부 Attribute만 반환하는 환경이 있으므로 실제 성공/오류/처리 중 각 1건의 XML Fixture를 보관하고 Parser Test를 작성해야 합니다.

## 4. 메시지 처리시간과 크기

완료 메시지:

```text
duration_ms = end_time - start_time
```

진행 메시지:

```text
age_seconds = collector_observed_at - start_time
```

30분 이상은 `LONG_RUNNING` Incident로 Upsert합니다. 완료 시각이 나중에 들어오면 기존 Long-running Incident의 `resolved_at`을 자동 기록합니다.

이 처리시간은 wall-clock입니다. Adapter 내부 Module별 순수 처리시간이 필요하면 SAP Performance Monitor 또는 CPA/Module 측정값이 추가로 필요합니다.

메시지 크기는 SAP 응답 메타데이터의 byte 값만 사용합니다. 크기를 계산하기 위해 Payload를 가져오면 안 됩니다.

## 5. SAP Performance Monitor

NWA/PIMON 화면에 집계가 보인다는 사실만으로 외부 공개 API가 존재한다고 가정하지 않습니다.

실제 PO의 WS Navigator/WSDL 목록에서 지원되는 Performance 관련 Service가 확인되면:

1. 읽기 전용 계정으로 WSDL probe
2. 5분/한 I/F 범위로 단일 호출
3. 총건수·평균/최대 처리시간·평균/최대 크기를 로컬 집계와 비교
4. PO CPU/Heap/DB elapsed 확인
5. 공식 지원 여부를 Basis/SAP 문서로 승인

지원 WSDL이 없다면 현재 구현처럼 Message Metadata를 5분 단위로 수집해 로컬 집계합니다. NWA HTML Scraping과 PO 내부 DB 직접 조회는 기본 설계에서 제외합니다.

## 6. Channel Status/Start/Stop

지원되는 런타임 제어 경계:

```http
GET /AdapterFramework/ChannelAdminServlet
  ?party=*
  &service=BS_ERP
  &channel=CC_ORDER
  &action=status
```

`action=start`, `action=stop`도 같은 형식입니다. 임의 선택 N개는 채널별 요청을 제한된 동시성으로 호출하고 결과를 개별 저장합니다. External Control 활성화 전환은 공개 action으로 가정하지 않고 NWA에서 수행합니다.

현재 `SapChannelService._control_live`는 아직 연결되지 않았습니다. 내부망에서는 Directory Change가 아니라 ChannelAdminServlet Client로 교체해야 합니다.

## 7. CPA Cache

CPA Cache는 외부 SOAP Directory API가 아닙니다. 일반적인 구조:

```text
PO Pulse Backend
  → HTTPS/SOAP
PO 내부 Custom Agent
  → CPAFactory / CPALookupManager
  → Channel, Binding, ModuleConfig, Node Cache
```

우선 반환할 데이터는 `channel_present`, `binding`, `module_sequence`, `configuration_hash`, `node`, `collected_at`입니다. Password 원문은 Browser/API/DB에 반환하지 않습니다. CPA 기능은 이번 단계의 코드에 포함하지 않았습니다.

## 8. 권한 분리

최소 세 계정으로 분리하는 것을 권장합니다.

```text
po-monitor-reader       Directory/Message/Status 조회
po-channel-operator     Channel Start/Stop
po-directory-deployer  Directory Change/Change List Activate
```

Frontend에 SAP 자격증명을 전달하지 않습니다. `.env`도 Git에 Commit하지 않습니다. SOAP 로그에서 Authorization, Cookie, Payload, Password Attribute를 마스킹합니다.

