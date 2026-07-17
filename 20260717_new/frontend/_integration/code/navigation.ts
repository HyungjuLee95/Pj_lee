import type { View } from "../types/monitor";

export const navGroups: {
  label: string;
  items: { id: View; label: string; icon: string; badge?: string }[];
}[] = [
  { label: "MONITOR", items: [{ id: "overview", label: "통합 현황", icon: "⌁" }] },
  {
    label: "NEW MONITORING",
    items: [
      { id: "system-dashboard", label: "시스템·모듈 현황", icon: "▦" },
      { id: "performance-analysis", label: "성능·트랜잭션", icon: "⌁" },
      { id: "incident-history", label: "위험 메시지 이력", icon: "!" },
      { id: "collector-status", label: "수집기 상태", icon: "↻" },
    ],
  },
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
      { id: "namespace-inventory", label: "시스템 I/F 현황", icon: "⌘" },
      { id: "system-topology", label: "시스템 연결 관계", icon: "⌬" },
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
