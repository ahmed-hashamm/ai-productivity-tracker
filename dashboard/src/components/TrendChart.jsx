import {
  BarChart,
  Bar,
  CartesianGrid,
  XAxis,
  YAxis,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts";
import { CATEGORIES, COLORS, fmt } from "../utils";

function CustomTooltip({ active, payload, label }) {
  if (!active || !payload?.length) return null;
  const total = payload.reduce((sum, p) => sum + (p.value || 0), 0);
  return (
    <div className="chart-tooltip">
      <div className="chart-tooltip-title mono">
        {label} · {fmt(total)}
      </div>
      {payload
        .filter((p) => p.value > 0)
        .map((p) => (
          <div key={p.dataKey} className="chart-tooltip-row">
            <span style={{ display: "flex", alignItems: "center", gap: 6 }}>
              <span className="swatch" style={{ background: p.color }} />
              {p.dataKey}
            </span>
            <span className="mono">{fmt(p.value)}</span>
          </div>
        ))}
    </div>
  );
}

export default function TrendChart({ daily }) {
  const rows = Object.entries(daily).map(([day, cats]) => {
    const row = { day: day.slice(5) };
    CATEGORIES.forEach((c) => (row[c] = Math.round(cats[c] || 0)));
    return row;
  });
  const hasData = rows.some((r) => CATEGORIES.some((c) => r[c] > 0));
  if (!hasData) return <p className="muted">No activity recorded in this period yet.</p>;

  return (
    <ResponsiveContainer width="100%" height={300}>
      <BarChart data={rows} margin={{ top: 8, right: 8, left: -8, bottom: 0 }}>
        <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="var(--border)" />
        <XAxis
          dataKey="day"
          tick={{ fill: "var(--muted)", fontSize: 12 }}
          axisLine={{ stroke: "var(--border)" }}
          tickLine={false}
        />
        <YAxis
          width={58}
          unit="m"
          tick={{ fill: "var(--muted)", fontSize: 12 }}
          axisLine={false}
          tickLine={false}
        />
        <Tooltip content={<CustomTooltip />} cursor={{ fill: "rgba(148, 163, 184, 0.08)" }} />
        <Legend wrapperStyle={{ fontSize: 12, paddingTop: 8 }} />
        {CATEGORIES.map((c) => (
          <Bar key={c} dataKey={c} stackId="a" fill={COLORS[c]} maxBarSize={38} />
        ))}
      </BarChart>
    </ResponsiveContainer>
  );
}
