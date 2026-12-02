const API =
  import.meta.env.VITE_API_URL ||
  (window.location.port === "5173" ? "http://localhost:8000" : "");
const KEY_NAME = "tracker_api_key";

export const getKey = () => sessionStorage.getItem(KEY_NAME) || "";
export const setKey = (k) => sessionStorage.setItem(KEY_NAME, k);
export const clearKey = () => sessionStorage.removeItem(KEY_NAME);

export function initKeyFromHash() {
  const hash = window.location.hash || "";
  if (!hash.startsWith("#key=")) return getKey();
  const key = decodeURIComponent(hash.slice(5)).trim();
  if (key) setKey(key);
  window.history.replaceState(null, "", window.location.pathname + window.location.search);
  return key || getKey();
}

async function request(path, options = {}) {
  const res = await fetch(`${API}${path}`, {
    ...options,
    headers: { "x-api-key": getKey(), "Content-Type": "application/json" },
  });
  if (res.status === 401) {
    clearKey();
    throw new Error("unauthorized");
  }
  if (!res.ok) throw new Error(`Request failed: ${res.status}`);
  return res.json();
}

export const get = (path) => request(path);

export const setRule = (app, category) =>
  request("/rules", { method: "PUT", body: JSON.stringify({ app, category }) });

