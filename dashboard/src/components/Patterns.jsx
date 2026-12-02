export default function Patterns({ patterns }) {
  return (
    <div className="patterns-grid">
      {patterns.map((p) => (
        <div key={p.cluster} className="pattern-card">
          <div className="pattern-top">
            <span className="pattern-title">Pattern {p.cluster + 1}</span>
            <span className="pattern-hour">
              ~{String(Math.round(p.avg_hour)).padStart(2, "0")}:00
            </span>
          </div>
          <div className="muted small mono">{p.samples.toLocaleString()} samples</div>
          <div className="chip-row">
            {p.top_apps.map((app) => (
              <span key={app} className="chip">
                {app}
              </span>
            ))}
          </div>
        </div>
      ))}
    </div>
  );
}
