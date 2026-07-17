# Backend 10 — 기존 채널 기능 연결 상태

## 코드

- `code/router.py`: 신규 Capability 안내 API
- `code/existing/sap_po.py`: 기존 SAP PO Router 스냅샷
- `code/existing/sap_cc_service.py`: 기존 Channel Service 스냅샷
- `code/existing/channel.py`: Start/Stop Request Schema

## Capability API

```http
GET /api/new-features/channel-operations/capabilities
```

기존 REST:

```text
GET  /api/sap-po/channels/inventory
GET  /api/sap-po/channels/detail
POST /api/sap-po/channels/control
```

Control Request:

```json
{
  "sid":"PMP",
  "action":"STOP",
  "channels":[
    {"component_id":"BS_ERP","channel_id":"CC_ORDER"}
  ]
}
```

## 실제 Runtime 경계

```http
GET /AdapterFramework/ChannelAdminServlet
  ?party=*
  &service=BS_ERP
  &channel=CC_ORDER
  &action=status
```

`action=start|stop|status`를 사용합니다. External Control 활성화 전환은 공개 action으로 추측하지 않고 NWA에서 수행합니다.

현재 기존 `SapChannelService`의 Live Method는 미연결 상태입니다. 내부망에서는 Directory Change가 아니라 ChannelAdminServlet Client로 연결해야 합니다.

