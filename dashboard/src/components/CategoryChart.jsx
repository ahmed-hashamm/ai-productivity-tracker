import { PieChart, Pie, Cell, Tooltip, ResponsiveContainer } from "recharts";
import { CATEGORIES, COLORS, fmt } from "../utils";

function CustomTooltip({ active, payload }) {
  if (!active || !payload?.length) return null;
  const item = payload[0];
  return (
    <div className="chart-tooltip">
      <div className="chart-tooltip-row">
        <span style={{ display: "flex", alignItems: "center", gap: 6 }}>
          <span className="swatch" style={{ background: item.payload.fill }} />
          {item.name}
        </span>
        <strong className="mono">{fmt(item.value)}</strong>
      </div>
    </div>
  );
}

export default function CategoryChart({ data }) {
  const rows = CATEGORIES.map((name) => ({
    name,
    value: Math.round(data[name] || 0),
    fill: COLORS[name] || COLORS.Other,
  })).filter((r) => r.value > 0);

  const total = rows.reduce((sum, r) => sum + r.value, 0);
  if (!rows.length) return <p className="muted">No activity recorded in this period yet.</p>;

  return (
    <div>
      <div style={{ position: "relative", height: 230 }}>
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Pie
              data={rows}
              dataKey="value"
              nameKey="name"
              innerRadius={64}
              outerRadius={94}
              paddingAngle={3}
              stroke="none"
            >
              {rows.map((r) => (
                <Cell key={r.name} fill={r.fill} />
              ))}
            </Pie>
            <Tooltip content={<CustomTooltip />} />
          </PieChart>
        </ResponsiveContainer>
        <div
          style={{
            position: "absolute",
            inset: 0,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            justifyContent: "center",
            pointerEvents: "none",
          }}
        >
          <span className="muted small">Total</span>
          <strong className="mono" style={{ fontSize: "1.15rem" }}>
            {fmt(total)}
          </strong>
        </div>
      </div>

      <div className="cat-legend">
        {rows.map((r) => (
          <div key={r.name} className="cat-pill">
            <span className="cat-pill-left">
              <span className="swatch" style={{ background: r.fill }} />
              <span>{r.name}</span>
            </span>
            <span className="mono muted">{fmt(r.value)}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
