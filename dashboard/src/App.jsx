import { useCallback, useEffect, useState } from "react";
import { clearKey, get, initKeyFromHash, setKey } from "./api";
import Login from "./components/Login";
import KpiCards from "./components/KpiCards";
import CategoryChart from "./components/CategoryChart";
import TrendChart from "./components/TrendChart";
import TopApps from "./components/TopApps";
import Alerts from "./components/Alerts";
import Patterns from "./components/Patterns";

const RANGES = [
  { label: "24 hours", days: 1 },
  { label: "7 days", days: 7 },
  { label: "30 days", days: 30 },
];

function getInitialTheme() {
  const saved = localStorage.getItem("tracker_theme");
  if (saved === "light" || saved === "dark") return saved;
  return window.matchMedia?.("(prefers-color-scheme: light)").matches ? "light" : "dark";
}

export default function App() {
  const [authed, setAuthed] = useState(Boolean(initKeyFromHash()));
  const [loginError, setLoginError] = useState("");
  const [days, setDays] = useState(7);
  const [data, setData] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [lastUpdated, setLastUpdated] = useState("");
  const [theme, setTheme] = useState(getInitialTheme);

  useEffect(() => {
    document.documentElement.setAttribute("data-theme", theme);
    localStorage.setItem("tracker_theme", theme);
  }, [theme]);

  const load = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const [kpis, byCat, daily, apps, alerts, patterns] = await Promise.all([
        get(`/kpis?days=${days}`),
        get(`/usage/by-category?days=${days}`),
        get(`/usage/daily?days=${days}`),
        get(`/usage/top-apps?days=${days}`),
        get("/alerts"),
        get("/patterns?days=7").catch(() => []),
      ]);
      setData({ kpis, byCat, daily, apps, alerts, patterns });
      setLastUpdated(new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }));
    } catch (e) {
      if (e.message === "unauthorized") {
        setLoginError("That API key was not accepted.");
        setAuthed(false);
      } else {
        setError("Could not load data. Make sure the desktop tracker or API is running on port 8000.");
      }
    } finally {
      setLoading(false);
    }
  }, [days]);

  useEffect(() => {
    if (authed) load();
  }, [authed, load]);

  useEffect(() => {
    if (!authed) return undefined;
    const id = setInterval(load, 60000);
    return () => clearInterval(id);
  }, [authed, load]);

  if (!authed) {
    return (
      <Login
        error={loginError}
        onSubmit={(key) => {
          setKey(key);
          setLoginError("");
          setAuthed(true);
        }}
      />
    );
  }

  const hasPatterns = Boolean(data?.patterns?.length);

  return (
    <div className="app">
      <header className="topbar">
        <div className="brand">
          <img className="brand-icon" src="/favicon.svg" alt="" />
          <div>
            <h1 className="brand-title">AI Productivity Tracker</h1>
            <div className="brand-sub">
              <span className="live-dot" />
              <span>Focus Telemetry</span>
              {lastUpdated && <span className="mono">· Updated {lastUpdated}</span>}
            </div>
          </div>
        </div>

        <div className="controls">
          <div className="segmented" role="group" aria-label="Time range">
            {RANGES.map((r) => (
              <button
                key={r.days}
                type="button"
                className={`seg-btn ${r.days === days ? "active" : ""}`}
                onClick={() => setDays(r.days)}
              >
                {r.label}
              </button>
            ))}
          </div>

          <button type="button" className="btn btn-primary" onClick={load} disabled={loading}>
            {loading ? "Refreshing..." : "Refresh"}
          </button>

          <button
            type="button"
            className="btn"
            onClick={() => setTheme((t) => (t === "dark" ? "light" : "dark"))}
            title="Toggle color theme"
          >
            {theme === "dark" ? "Light" : "Dark"}
          </button>

          <button
            type="button"
            className="btn"
            onClick={() => {
              clearKey();
              setData(null);
              setAuthed(false);
            }}
            title="Lock dashboard"
          >
            Lock
          </button>
        </div>
      </header>

      {error && (
        <div className="alert exceeded" style={{ marginBottom: 16 }}>
          <span className="alert-badge">Offline</span>
          <span>{error}</span>
        </div>
      )}

      {!data && !error && (
        <div className="kpis">
          <div className="skeleton" />
          <div className="skeleton" />
          <div className="skeleton" />
        </div>
      )}

      {data && (
        <>
          <KpiCards kpis={data.kpis} />
          <div className="bento">
            <section className="card span-5">
              <div className="card-head">
                <h2>Time by Category</h2>
                <span className="card-tag">Distribution</span>
              </div>
              <CategoryChart data={data.byCat} />
            </section>

            <section className="card span-7">
              <div className="card-head">
                <h2>Alerts &amp; Focus Guardrails</h2>
                <span className="card-tag">120m Social · 90m Rest</span>
              </div>
              <Alerts alerts={data.alerts} />
            </section>

            <section className="card span-12">
              <div className="card-head">
                <h2>Daily Usage Trend</h2>
                <span className="card-tag">Minutes per day</span>
              </div>
              <TrendChart daily={data.daily} />
            </section>

            <section className={`card ${hasPatterns ? "span-7" : "span-12"}`}>
              <div className="card-head">
                <h2>Top Applications</h2>
                <span className="card-tag">Editable rules</span>
              </div>
              <TopApps apps={data.apps} onChanged={load} />
            </section>

            {hasPatterns && (
              <section className="card span-5">
                <div className="card-head">
                  <h2>Usage Patterns</h2>
                  {/* <span className="card-tag">K-Means Clusters</span> */}
                </div>
                <Patterns patterns={data.patterns} />
              </section>
            )}
          </div>
        </>
      )}
    </div>
  );
}
