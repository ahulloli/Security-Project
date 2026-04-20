import { useState } from "react";
import { logsApi, LogEntry } from "../services/api";
import Card from "../components/Card";
import { format } from "date-fns";
import { Search } from "lucide-react";

export default function LogSearch() {
  const [params, setParams] = useState({ username: "", ip_address: "", event_type: "", source: "" });
  const [results, setResults] = useState<LogEntry[]>([]);
  const [count, setCount] = useState(0);
  const [loading, setLoading] = useState(false);
  const [searched, setSearched] = useState(false);

  const search = async () => {
    setLoading(true);
    setSearched(true);
    const body = Object.fromEntries(Object.entries(params).filter(([, v]) => v !== ""));
    const r = await logsApi.search(body);
    setResults(r.data.results);
    setCount(r.data.count);
    setLoading(false);
  };

  const set = (k: string) => (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) =>
    setParams(p => ({ ...p, [k]: e.target.value }));

  return (
    <div>
      <h1 style={{ fontSize: 22, fontWeight: 700, marginBottom: 24 }}>Log Search</h1>

      <Card style={{ marginBottom: 20 }}>
        <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(180px, 1fr))", gap: 12 }}>
          <div>
            <label style={{ fontSize: 11, color: "var(--text-muted)", display: "block", marginBottom: 4 }}>Username</label>
            <input placeholder="alice" value={params.username} onChange={set("username")} style={{ width: "100%" }} />
          </div>
          <div>
            <label style={{ fontSize: 11, color: "var(--text-muted)", display: "block", marginBottom: 4 }}>IP Address</label>
            <input placeholder="1.2.3.4" value={params.ip_address} onChange={set("ip_address")} style={{ width: "100%" }} />
          </div>
          <div>
            <label style={{ fontSize: 11, color: "var(--text-muted)", display: "block", marginBottom: 4 }}>Event Type</label>
            <select value={params.event_type} onChange={set("event_type")} style={{ width: "100%" }}>
              <option value="">Any</option>
              <option value="login">login</option>
              <option value="failed_login">failed_login</option>
              <option value="file_access">file_access</option>
              <option value="privilege_change">privilege_change</option>
            </select>
          </div>
          <div>
            <label style={{ fontSize: 11, color: "var(--text-muted)", display: "block", marginBottom: 4 }}>Source</label>
            <input placeholder="auth_service" value={params.source} onChange={set("source")} style={{ width: "100%" }} />
          </div>
        </div>
        <div style={{ marginTop: 14 }}>
          <button
            onClick={search}
            disabled={loading}
            style={{ background: "var(--primary)", color: "white", display: "flex", alignItems: "center", gap: 6 }}
          >
            <Search size={14} /> {loading ? "Searching..." : "Search"}
          </button>
        </div>
      </Card>

      {searched && (
        <Card title={`Results (${count})`}>
          {results.length === 0
            ? <p style={{ color: "var(--text-muted)", fontSize: 13 }}>No logs found.</p>
            : (
              <table>
                <thead>
                  <tr>
                    <th>Time</th>
                    <th>Source</th>
                    <th>Event</th>
                    <th>User</th>
                    <th>IP</th>
                    <th>Location</th>
                    <th>File / Priv</th>
                    <th>Status</th>
                  </tr>
                </thead>
                <tbody>
                  {results.map(l => (
                    <tr key={l.id}>
                      <td style={{ fontSize: 11, color: "var(--text-muted)", whiteSpace: "nowrap" }}>
                        {format(new Date(l.timestamp), "MMM d HH:mm:ss")}
                      </td>
                      <td style={{ fontFamily: "monospace", fontSize: 12 }}>{l.source}</td>
                      <td style={{ fontFamily: "monospace", fontSize: 12, color: l.event_type === "failed_login" ? "var(--red)" : "var(--text)" }}>
                        {l.event_type}
                      </td>
                      <td>{l.username ?? "—"}</td>
                      <td style={{ fontFamily: "monospace", fontSize: 12 }}>{l.ip_address ?? "—"}</td>
                      <td style={{ fontSize: 12, color: "var(--text-muted)" }}>{[l.city, l.country].filter(Boolean).join(", ") || "—"}</td>
                      <td style={{ fontSize: 12 }}>{l.file_path ?? l.privilege_level ?? "—"}</td>
                      <td>
                        {l.success == null ? "—" : l.success
                          ? <span style={{ color: "var(--green)", fontSize: 12 }}>✓</span>
                          : <span style={{ color: "var(--red)", fontSize: 12 }}>✗</span>}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
        </Card>
      )}
    </div>
  );
}
