import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { alertsApi, Alert } from "../services/api";
import SeverityBadge from "../components/SeverityBadge";
import StatusBadge from "../components/StatusBadge";
import Card from "../components/Card";
import { format } from "date-fns";
import { RefreshCw, ChevronRight } from "lucide-react";

const STATUS_FILTERS = ["all", "open", "investigating", "resolved"];

export default function Alerts() {
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [filter, setFilter] = useState("all");
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  const load = () => {
    setLoading(true);
    alertsApi.list(filter === "all" ? undefined : filter)
      .then(r => setAlerts(r.data))
      .finally(() => setLoading(false));
  };

  useEffect(load, [filter]);

  return (
    <div>
      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 24 }}>
        <h1 style={{ fontSize: 22, fontWeight: 700 }}>Alerts</h1>
        <button
          onClick={load}
          style={{ background: "var(--surface2)", color: "var(--text)", display: "flex", alignItems: "center", gap: 6 }}
        >
          <RefreshCw size={14} /> Refresh
        </button>
      </div>

      <div style={{ display: "flex", gap: 8, marginBottom: 20 }}>
        {STATUS_FILTERS.map(s => (
          <button
            key={s}
            onClick={() => setFilter(s)}
            style={{
              background: filter === s ? "var(--primary)" : "var(--surface2)",
              color: filter === s ? "white" : "var(--text-muted)",
              textTransform: "capitalize",
            }}
          >
            {s}
          </button>
        ))}
      </div>

      <Card>
        {loading ? (
          <p style={{ color: "var(--text-muted)", fontSize: 13 }}>Loading...</p>
        ) : alerts.length === 0 ? (
          <p style={{ color: "var(--text-muted)", fontSize: 13 }}>No alerts found.</p>
        ) : (
          <table>
            <thead>
              <tr>
                <th>Severity</th>
                <th>Rule</th>
                <th>User / IP</th>
                <th>Description</th>
                <th>Status</th>
                <th>Time</th>
                <th></th>
              </tr>
            </thead>
            <tbody>
              {alerts.map(a => (
                <tr key={a.id} style={{ cursor: "pointer" }} onClick={() => navigate(`/alerts/${a.id}`)}>
                  <td><SeverityBadge severity={a.severity} /></td>
                  <td style={{ fontFamily: "monospace", fontSize: 12 }}>{a.rule}</td>
                  <td>
                    <div style={{ fontSize: 13 }}>{a.username ?? "—"}</div>
                    <div style={{ fontSize: 11, color: "var(--text-muted)" }}>{a.ip_address ?? ""}</div>
                  </td>
                  <td style={{ maxWidth: 300, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
                    {a.description}
                  </td>
                  <td><StatusBadge status={a.status} /></td>
                  <td style={{ fontSize: 12, color: "var(--text-muted)" }}>
                    {format(new Date(a.timestamp), "MMM d, HH:mm")}
                  </td>
                  <td><ChevronRight size={14} color="var(--text-muted)" /></td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </Card>
    </div>
  );
}
