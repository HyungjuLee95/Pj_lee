import type { Channel, HrdRow } from "../types/monitor";

export const initialChannels: Channel[] = [
  { id: 1, component: "H00164_P", channel: "JDBC_Sender_DIST_HRD00409", system: "PMP", direction: "Sender", status: "Running", latency: "42ms", updated: "방금 전" },
  { id: 2, component: "H00164_P", channel: "REST_Receiver_EMPLOYEE_SYNC", system: "PMP", direction: "Receiver", status: "Running", latency: "61ms", updated: "12초 전" },
  { id: 3, component: "H00218_Q", channel: "SOAP_Sender_ORACLE_IFS", system: "POQ", direction: "Sender", status: "Error", latency: "—", updated: "2분 전" },
  { id: 4, component: "H00164_P", channel: "FILE_Receiver_HRD_BATCH", system: "PMP", direction: "Receiver", status: "Stopped", latency: "—", updated: "18분 전" },
  { id: 5, component: "H00302_P", channel: "JDBC_Receiver_WORKSPACE", system: "PMP", direction: "Receiver", status: "Running", latency: "87ms", updated: "1분 전" },
];

export const activity = [
  { tone: "green", title: "HRD 배치 처리 완료", meta: "HRD00409 · 1,284건 · 20:41:12" },
  { tone: "red", title: "SOAP 채널 연결 실패", meta: "SOAP_Sender_ORACLE_IFS · 재시도 3/5" },
  { tone: "blue", title: "Oracle 동기화 완료", meta: "IFS_DEF_INFO_TMP · 20:38:04" },
  { tone: "amber", title: "채널 수동 중지", meta: "FILE_Receiver_HRD_BATCH · admin" },
];

export const fallbackHrdRows: HrdRow[] = [
  { if_id: "HRD00409", dist_if_id: "JDBC4_Receiver_DIST_HRD00409", table_name: "MDM_IF_FA", batch_tm: "02:00", company_cd: ["1000", "2000", "3000"], dist_cnt: 2, match_type: "EXTERNAL", sid: "PMP" },
  { if_id: "HRD00510", dist_if_id: "JDBC4_Receiver_DIST_HRD00510", table_name: "EMPLOYEE_IF", batch_tm: "03:30", company_cd: ["1000"], dist_cnt: 1, match_type: "INTERNAL", sid: "PMP" },
];
