import { useEffect, useState } from "react";
import { alertsApi } from "../services/api";
import Card from "../components/Card";
import { format } from "date-fns";
import { RefreshCw } from "lucide-react";

export default function Response() {
  const [blockedIps, setBlockedIps] = useState<any[]>([]);
  const [suspicious, setSuspicious] = useState<any[]>([]);
  const [tickets, setTickets] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  const load = () => {
    setLoading(true);
    Promise.all([
      alertsApi.listBlockedIps().then(r => setBlockedIps(r.data)),
      alertsApi.listSuspicious().then(r => setSuspicious(r.data)),
      alertsApi.listTickets().then(r => setTickets(r.data)),
    ]).finally(() => setLoading(false));
  };

  useEffect(load, []);

  return (
    <div>
      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 24 }}>
        <h1 style={{ fontSize: 22, fontWeight: 700 }}>Response Actions</h1>
        <button onClick={load} style={{ background: "var(--surface2)", color: "var(--text)", display: "flex", alignItems: "center", gap: 6 }}>
          <RefreshCw size={14} /> Refresh
        </button>
      </div>

      {loading ? <p style={{ color: "var(--text-muted)" }}>Loading...</p> : (
        <div style={{ display: "flex", flexDirection: "column", gap: 20 }}>
          <Card title={`Blocked IPs (${blockedIps.length})`}>
            {blockedIps.length === 0
              ? <p style={{ color: "var(--text-muted)", fontSize: 13 }}>No blocked IPs.</p>
              : (
                <table>
                  <thead><tr><th>IP Address</th><th>Reason</th><th>Alert</th><th>Blocked At</th></tr></thead>
                  <tbody>
                    {blockedIps.map(ip => (
                      <tr key={ip.ip_address}>
                        <td style={{ fontFamily: "monospace", color: "var(--red)" }}>{ip.ip_address}</td>
                        <td style={{ fontSize: 13 }}>{ip.reason}</td>
                        <td style={{ fontSize: 12, color: "var(--text-muted)", fontFamily: "monospace" }}>{ip.alert_id?.slice(0, 8) ?? "—"}</td>
                        <td style={{ fontSize: 12, color: "var(--text-muted)" }}>{format(new Date(ip.blocked_at), "PPpp")}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              )}
          </Card>

          <Card title={`Suspicious Accounts (${suspicious.length})`}>
            {suspicious.length === 0
              ? <p style={{ color: "var(--text-muted)", fontSize: 13 }}>No flagged accounts.</p>
              : (
                <table>
                  <thead><tr><th>Username</th><th>Reason</th><th>Alert</th><th>Flagged At</th></tr></thead>
                  <tbody>
                    {suspicious.map(acc => (
                      <tr key={acc.username}>
                        <td style={{ color: "var(--orange)" }}>{acc.username}</td>
                        <td style={{ fontSize: 13 }}>{acc.reason}</td>
                        <td style={{ fontSize: 12, color: "var(--text-muted)", fontFamily: "monospace" }}>{acc.alert_id?.slice(0, 8) ?? "—"}</td>
                        <td style={{ fontSize: 12, color: "var(--text-muted)" }}>{format(new Date(acc.flagged_at), "PPpp")}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              )}
          </Card>

          <Card title={`Incident Tickets (${tickets.length})`}>
            {tickets.length === 0
              ? <p style={{ color: "var(--text-muted)", fontSize: 13 }}>No tickets.</p>
              : (
                <table>
                  <thead><tr><th>Title</th><th>Severity</th><th>Status</th><th>Alert</th><th>Created</th></tr></thead>
                  <tbody>
                    {tickets.map(t => (
                      <tr key={t.id}>
                        <td>{t.title}</td>
                        <td style={{ textTransform: "capitalize", color: t.severity === "critical" ? "var(--red)" : t.severity === "high" ? "var(--orange)" : "var(--text)" }}>
                          {t.severity}
                        </td>
                        <td style={{ textTransform: "capitalize" }}>{t.status}</td>
                        <td style={{ fontSize: 12, color: "var(--text-muted)", fontFamily: "monospace" }}>{t.alert_id.slice(0, 8)}</td>
                        <td style={{ fontSize: 12, color: "var(--text-muted)" }}>{format(new Date(t.created_at), "PPpp")}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              )}
          </Card>
        </div>
      )}
    </div>
  );
}
