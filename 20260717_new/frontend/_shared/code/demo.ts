import type { CollectorStatus, DashboardSummary, IncidentRow, InterfaceRow, PerformanceRow } from "./types";

export const demoDashboard: DashboardSummary = {
  period_hours: 24,
  totals: {
    total: 846230,
    success: 834912,
    error: 1738,
    processing: 9580,
    average_size_bytes: 184320,
    max_size_bytes: 2480000,
    average_duration_ms: 1320,
    max_duration_ms: 28450,
  },
  hourly: Array.from({ length: 12 }, (_, index) => ({
    hour: `${String(index + 8).padStart(2, "0")}:00`,
    total: 41000 + index * 3150 + ((index % 3) * 7200),
    success: 40500 + index * 3050,
    error: 42 + ((index * 13) % 71),
    processing: 120 + ((index * 17) % 180),
  })),
  modules: [
    { module_name: "ERP-MM", total: 228120, success: 226014, error: 438, processing: 1668 },
    { module_name: "GMDM-MATERIAL", total: 183220, success: 181945, error: 367, processing: 908 },
    { module_name: "POP", total: 145820, success: 143980, error: 404, processing: 1436 },
    { module_name: "PMP", total: 126340, success: 124981, error: 291, processing: 1068 },
    { module_name: "PEP", total: 91680, success: 90424, error: 143, processing: 1113 },
    { module_name: "PDP", total: 71050, success: 67568, error: 95, processing: 3387 },
  ],
  open_incidents: { long_running: 4, errors: 12 },
};

export const demoInterfaces: InterfaceRow[] = [
  { id: 1, sid: "POP", interface_name: "IF_ERP_GMDM_MATERIAL", namespace: "http://company/interfaces/HQ0001/HQ0164", source_system: "HQ0001", target_system: "HQ0164", module_name: "ERP-MM" },
  { id: 2, sid: "PMP", interface_name: "IF_ERP_GMDM_CUSTOMER", namespace: "http://company/interfaces/HQ0001/HQ0164", source_system: "HQ0001", target_system: "HQ0164", module_name: "ERP-SD" },
  { id: 3, sid: "PEP", interface_name: "IF_GMDM_ERP_MASTER", namespace: "http://company/interfaces/HQ0164/HQ0001", source_system: "HQ0164", target_system: "HQ0001", module_name: "GMDM-MATERIAL" },
  { id: 4, sid: "PDP", interface_name: "IF_POP_ERP_ORDER", namespace: "http://company/interfaces/HQ1001/HQ0001", source_system: "HQ1001", target_system: "HQ0001", module_name: "POP" },
  { id: 5, sid: "PMP", interface_name: "IF_PMP_GMDM_STATUS", namespace: "http://company/interfaces/HQ1002/HQ0164", source_system: "HQ1002", target_system: "HQ0164", module_name: "PMP" },
];

export const demoPerformance: PerformanceRow[] = demoInterfaces.map((row, index) => ({
  ...row,
  total: 92410 - index * 7290,
  success: 91380 - index * 7210,
  error: 24 + index * 11,
  processing: 1006 - index * 69,
  average_size_bytes: 94000 + index * 48000,
  max_size_bytes: 1240000 + index * 172000,
  average_duration_ms: 820 + index * 260,
  max_duration_ms: 9400 + index * 2170,
}));

export const demoIncidents: IncidentRow[] = [
  { incident_key: "LONG_RUNNING:POP:001", incident_type: "LONG_RUNNING", sid: "POP", message_id: "7f1a…001", interface_name: "IF_POP_ERP_ORDER", module_name: "POP", status: "PROCESSING", first_seen_at: "2026-07-16T10:12:00+09:00", age_seconds: 2580, detail: "30분 이상 처리 중" },
  { incident_key: "ERROR:PMP:002", incident_type: "ERROR", sid: "PMP", message_id: "9ab2…002", interface_name: "IF_PMP_GMDM_STATUS", module_name: "PMP", status: "ERROR", first_seen_at: "2026-07-16T10:31:00+09:00", age_seconds: 0, detail: "HTTP 500: target timeout" },
  { incident_key: "LONG_RUNNING:PEP:003", incident_type: "LONG_RUNNING", sid: "PEP", message_id: "c184…003", interface_name: "IF_GMDM_ERP_MASTER", module_name: "GMDM-MATERIAL", status: "PROCESSING", first_seen_at: "2026-07-16T09:48:00+09:00", age_seconds: 4740, detail: "30분 이상 처리 중" },
];

export const demoCollectors: CollectorStatus[] = ["POP", "PMP", "PEP", "PDP"].map((sid, index) => ({
  sid,
  last_window_end: `2026-07-16T11:${String(35 - index * 2).padStart(2, "0")}:00+09:00`,
  last_success_at: `2026-07-16T11:${String(35 - index * 2).padStart(2, "0")}:05+09:00`,
  status: "SUCCESS",
  item_count: 72 - index * 4,
  elapsed_ms: 410 + index * 83,
  detail: "purged=0",
}));

