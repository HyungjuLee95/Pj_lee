export function FeatureHeader({ eyebrow, title, description, children }: { eyebrow: string; title: string; description: string; children?: React.ReactNode }) {
  return (
    <div className="view-head new-feature-head">
      <div><span className="eyebrow">{eyebrow}</span><h2>{title}</h2><p>{description}</p></div>
      {children ? <div className="view-actions">{children}</div> : null}
    </div>
  );
}

