export type ApiEnvelope<T> = { success: boolean; data: T; meta?: Record<string, unknown> };

export type DashboardSummary = {
  period_hours: number;
  totals: {
    total: number;
    success: number;
    error: number;
    processing: number;
    average_size_bytes: number;
    max_size_bytes: number;
    average_duration_ms: number;
    max_duration_ms: number;
  };
  hourly: { hour: string; total: number; success: number; error: number; processing: number }[];
  modules: { module_name: string; total: number; success: number; error: number; processing: number }[];
  open_incidents: { long_running: number | null; errors: number | null };
};

export type InterfaceRow = {
  id: number;
  sid: string;
  interface_name: string;
  namespace: string;
  source_system: string;
  target_system: string;
  module_name: string;
};

export type InterfaceSummary = {
  system_code: string;
  total_count: number;
  source_count: number;
  target_count: number;
};

export type PerformanceRow = {
  sid: string;
  interface_name: string;
  source_system: string;
  target_system: string;
  module_name: string;
  total: number;
  success: number;
  error: number;
  processing: number;
  average_size_bytes: number;
  max_size_bytes: number;
  average_duration_ms: number;
  max_duration_ms: number;
};

export type IncidentRow = {
  incident_key: string;
  incident_type: "ERROR" | "LONG_RUNNING";
  sid: string;
  message_id: string;
  interface_name: string;
  module_name: string;
  status: string;
  first_seen_at: string;
  age_seconds: number;
  detail: string;
};

export type CollectorStatus = {
  sid: string;
  last_window_end: string | null;
  last_success_at: string | null;
  status: string;
  item_count: number;
  elapsed_ms: number;
  detail: string | null;
};

