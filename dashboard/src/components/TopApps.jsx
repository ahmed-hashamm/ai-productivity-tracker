import { useState } from "react";
import { setRule } from "../api";
import { CATEGORIES, COLORS, fmt } from "../utils";

export default function TopApps({ apps, onChanged }) {
  const [busy, setBusy] = useState("");
  const [error, setError] = useState("");

  const change = async (app, category) => {
    setBusy(app);
    setError("");
    try {
      await setRule(app, category);
      await onChanged();
    } catch {
      setError("Could not save that change.");
    } finally {
      setBusy("");
    }
  };

  if (!apps.length) return <p className="muted">No apps recorded in this period yet.</p>;
  const maxMinutes = Math.max(...apps.map((a) => a.minutes || 0), 1);

  return (
    <div className="table-wrap">
      {error && <p className="error">{error}</p>}
      <table>
        <thead>
          <tr>
            <th>Application</th>
            <th>Duration</th>
            <th>Category</th>
          </tr>
        </thead>
        <tbody>
          {apps.map((a) => {
            const color = COLORS[a.category] || COLORS.Other;
            const pct = Math.max(4, Math.round(((a.minutes || 0) / maxMinutes) * 100));
            return (
              <tr key={a.app}>
                <td>
                  <div className="app-cell">
                    <span className="app-avatar" style={{ color }}>
                      {a.app.replace(/\.exe$/i, "").slice(0, 2).toUpperCase()}
                    </span>
                    <span className="mono">{a.app}</span>
                  </div>
                </td>
                <td>
                  <div className="mono">{fmt(a.minutes)}</div>
                  <div className="app-bar-track">
                    <div className="app-bar-fill" style={{ width: `${pct}%`, background: color }} />
                  </div>
                </td>
                <td>
                  <select
                    className="cat-select"
                    value={a.category}
                    disabled={busy === a.app}
                    onChange={(e) => change(a.app, e.target.value)}
                  >
                    {CATEGORIES.map((c) => (
                      <option key={c} value={c}>
                        {c}
                      </option>
                    ))}
                  </select>
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>
      <p className="muted small" style={{ marginTop: 12, marginBottom: 0 }}>
        Changing a category updates all past and future sessions for that application.
      </p>
    </div>
  );
}
