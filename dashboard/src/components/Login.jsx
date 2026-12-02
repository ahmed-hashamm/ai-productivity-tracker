import { useState } from "react";

export default function Login({ onSubmit, error }) {
  const [value, setValue] = useState("");
  const [show, setShow] = useState(false);

  const submit = (e) => {
    e?.preventDefault();
    if (value.trim()) onSubmit(value.trim());
  };

  return (
    <div className="login-wrap">
      <form className="login-card" onSubmit={submit}>
        <div className="brand">
          <img className="brand-icon" src="/favicon.svg" alt="" />
          <div>
            <h1 className="brand-title">AI Productivity Tracker</h1>
            <div className="brand-sub">Local Telemetry Dashboard</div>
          </div>
        </div>

        <p className="muted small" style={{ margin: 0, lineHeight: 1.5 }}>
          Paste your API key from <strong>Copy API Key</strong> in the desktop tracker, or click{" "}
          <strong>Open Dashboard</strong> there to sign in automatically.
        </p>

        <div className="input-row">
          <input
            type={show ? "text" : "password"}
            className="text-input"
            value={value}
            placeholder="Enter API key"
            autoFocus
            onChange={(e) => setValue(e.target.value)}
          />
          <button type="button" className="btn" onClick={() => setShow((s) => !s)}>
            {show ? "Hide" : "Show"}
          </button>
        </div>

        <button type="submit" className="btn btn-primary" style={{ padding: "10px 14px" }}>
          Connect to Dashboard
        </button>

        {error && <p className="error">{error}</p>}
      </form>
    </div>
  );
}
