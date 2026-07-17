import { fetchJson } from "../api/client";
import type { ApiEnvelope, CollectorStatus, DashboardSummary, IncidentRow, InterfaceRow, InterfaceSummary, PerformanceRow } from "./types";

export const featureApi = {
  dashboard: (params: URLSearchParams) => fetchJson<ApiEnvelope<DashboardSummary>>(`/api/new-features/dashboard/summary?${params}`),
  interfaces: (params: URLSearchParams) => fetchJson<ApiEnvelope<InterfaceRow[]>>(`/api/new-features/interfaces?${params}`),
  systemSummary: (params: URLSearchParams) => fetchJson<ApiEnvelope<InterfaceSummary[]>>(`/api/new-features/interfaces/system-summary?${params}`),
  performance: (params: URLSearchParams) => fetchJson<ApiEnvelope<PerformanceRow[]>>(`/api/new-features/performance/interfaces?${params}`),
  incidents: (params: URLSearchParams) => fetchJson<ApiEnvelope<IncidentRow[]>>(`/api/new-features/incidents?${params}`),
  collectors: () => fetchJson<ApiEnvelope<CollectorStatus[]>>("/api/new-features/collector/status"),
  runCollectors: (sids: string[]) => fetchJson<ApiEnvelope<unknown[]>>("/api/new-features/collector/run", { method: "POST", body: JSON.stringify({ sids }) }),
  topology: (params: URLSearchParams) => fetchJson<ApiEnvelope<{ nodes: { id: string; label: string }[]; edges: { source: string; target: string; interface_count: number; interfaces: string[] }[] }>>(`/api/new-features/topology?${params}`),
};
