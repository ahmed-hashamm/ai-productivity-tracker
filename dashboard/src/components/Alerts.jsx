const BADGES = {
  forecast: "Heads up",
  rest: "Rest break",
  exceeded: "Limit hit",
};

export default function Alerts({ alerts }) {
  if (!alerts.length) {
    return (
      <div className="all-clear">
        <span className="all-clear-dot" />
        <div>
          <strong>All clear</strong>
          <div className="muted small">
            Social media and continuous focus streaks are within healthy limits.
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="alerts-stack">
      {alerts.map((a, i) => (
        <div key={i} className={`alert ${a.type}`}>
          <span className="alert-badge">{BADGES[a.type] || "Alert"}</span>
          <span>{a.message}</span>
        </div>
      ))}
    </div>
  );
}
