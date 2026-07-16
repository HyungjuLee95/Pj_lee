export type View =
  | "overview"
  | "channels"
  | "control"
  | "hrd"
  | "messages"
  | "audit"
  | "oracle"
  | "workspace"
  | "settings"
  | "system-dashboard"
  | "namespace-inventory"
  | "system-topology"
  | "performance-analysis"
  | "incident-history"
  | "collector-status";

export type Channel = {
  id: number;
  component: string;
  channel: string;
  system: string;
  direction: "Sender" | "Receiver";
  status: "Running" | "Stopped" | "Error";
  latency: string;
  updated: string;
};

export type HrdRow = {
  if_id: string;
  dist_if_id: string;
  table_name: string;
  batch_tm: string | null;
  company_cd: string[];
  dist_cnt: number;
  match_type: string;
  sid: string;
};
