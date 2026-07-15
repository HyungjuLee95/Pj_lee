export function MetricCard({ label, value, delta, tone, bars }: { label: string; value: string; delta: string; tone: string; bars: number[] }) {
  return (
    <article className="metric-card">
      <div className="metric-head"><span>{label}</span><button aria-label={`${label} 자세히`}>•••</button></div>
      <div className="metric-body"><strong>{value}</strong><span className={`metric-delta ${tone}`}>{delta}</span></div>
      <div className={`mini-bars ${tone}`} aria-hidden="true">
        {bars.map((height, index) => <i key={index} style={{ height: `${height}%` }} />)}
      </div>
    </article>
  );
}
