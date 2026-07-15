import type { Channel } from "../../types/monitor";

export function StatusPill({ status }: { status: Channel["status"] }) {
  const labels = { Running: "정상", Stopped: "중지", Error: "오류" };
  return <span className={`status-pill ${status.toLowerCase()}`}><i />{labels[status]}</span>;
}
