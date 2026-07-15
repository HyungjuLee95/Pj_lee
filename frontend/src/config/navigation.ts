import type { View } from "../types/monitor";

export const navGroups: {
  label: string;
  items: { id: View; label: string; icon: string; badge?: string }[];
}[] = [
  { label: "MONITOR", items: [{ id: "overview", label: "통합 현황", icon: "⌁" }] },
  {
    label: "SAP PO",
    items: [
      { id: "channels", label: "채널 모니터", icon: "◫", badge: "24" },
      { id: "control", label: "채널 제어", icon: "↯" },
      { id: "messages", label: "메시지 추적", icon: "⇄", badge: "3" },
    ],
  },
  {
    label: "INTERFACE",
    items: [
      { id: "hrd", label: "HRD 인터페이스", icon: "⌗" },
      { id: "audit", label: "Audit 로그", icon: "≡" },
      { id: "oracle", label: "Oracle 동기화", icon: "◉" },
    ],
  },
  {
    label: "MANAGEMENT",
    items: [
      { id: "workspace", label: "워크스페이스", icon: "□" },
      { id: "settings", label: "연결 설정", icon: "⚙" },
    ],
  },
];
