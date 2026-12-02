export const CATEGORIES = ["Productivity", "Social Media", "Entertainment", "Other"];

export const COLORS = {
  Productivity: "#22c55e",
  "Social Media": "#f43f5e",
  Entertainment: "#f59e0b",
  Other: "#64748b",
};

export const fmt = (minutes) => {
  const m = Math.round(minutes || 0);
  const h = Math.floor(m / 60);
  return h ? `${h}h ${m % 60}m` : `${m}m`;
};
