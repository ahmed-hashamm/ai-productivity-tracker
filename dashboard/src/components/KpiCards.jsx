import { fmt } from "../utils";

export default function KpiCards({ kpis }) {
  const cats = kpis.minutes_by_category || {};
  const total = Object.values(cats).reduce((a, b) => a + b, 0);
  const ratio = kpis.productivity_ratio;
  const pct = ratio == null ? null : Math.round(ratio * 100);
  const focusMin = kpis.longest_focus_minutes_today || 0;

  return (
    <div className="kpis">
      <div className="card kpi">
        <div className="kpi-top">
          <span className="kpi-label">Productivity Ratio</span>
          <span className="card-tag mono">{pct == null ? "--" : `${pct}%`}</span>
        </div>
        <div className="kpi-value">{pct == null ? "-" : `${pct}%`}</div>
        <div className="ratio-bar" aria-hidden="true">
          <div className="ratio-fill" style={{ width: `${pct ?? 0}%` }} />
        </div>
        <div className="kpi-hint">Productive vs. distracting share</div>
      </div>

      <div className="card kpi">
        <div className="kpi-top">
          <span className="kpi-label">Tracked Time</span>
          <span className="card-tag">Selected range</span>
        </div>
        <div className="kpi-value">{fmt(total)}</div>
        <div className="kpi-hint mono">
          Prod {fmt(cats.Productivity)} · Social {fmt(cats["Social Media"])}
        </div>
      </div>

      <div className="card kpi">
        <div className="kpi-top">
          <span className="kpi-label">Longest Focus Today</span>
          <span className="card-tag">{focusMin >= 45 ? "Deep work" : "Session"}</span>
        </div>
        <div className="kpi-value">{fmt(focusMin)}</div>
        <div className="kpi-hint">Uninterrupted productive streak</div>
      </div>
    </div>
  );
}
