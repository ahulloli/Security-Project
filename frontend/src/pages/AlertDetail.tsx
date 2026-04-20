import { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { alertsApi, Alert } from "../services/api";
import SeverityBadge from "../components/SeverityBadge";
import StatusBadge from "../components/StatusBadge";
import Card from "../components/Card";
import { format } from "date-fns";
import { ArrowLeft, Ban, UserX, Ticket } from "lucide-react";

export default function AlertDetail() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [alert, setAlert] = useState<Alert | null>(null);
  const [loading, setLoading] = useState(true);
  const [actionMsg, setActionMsg] = useState("");
  const [ticketForm, setTicketForm] = useState({ open: false, title: "", description: "", severity: "high" });
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    if (id) alertsApi.get(id).then(r => setAlert(r.data)).finally(() => setLoading(false));
  }, [id]);

  const reload = () => id && alertsApi.get(id).then(r => setAlert(r.data));

  const updateStatus = async (status: string) => {
    if (!id) return;
    setBusy(true);
    await alertsApi.updateStatus(id, status);
    await reload();
    setBusy(false);
  };

  const blockIp = async () => {
    if (!alert?.ip_address) return;
    setBusy(true);
    await alertsApi.blockIp(alert.ip_address, `Blocked from alert ${id}`, id);
    setActionMsg(`IP ${alert.ip_address} has been blocked.`);
    setBusy(false);
  };

  const markSuspicious = async () => {
    if (!alert?.username) return;
    setBusy(true);
    await alertsApi.markSuspicious(alert.username, `Flagged from alert ${id}`, id);
    setActionMsg(`Account ${alert.username} marked suspicious.`);
    setBusy(false);
  };

  const openTicket = async () => {
    if (!id) return;
    setBusy(true);
    await alertsApi.openTicket({ ...ticketForm, alert_id: id });
    setTicketForm(f => ({ ...f, open: false }));
    setActionMsg("Incident ticket created.");
    await reload();
    setBusy(false);
  };

  if (loading) return <p style={{ color: "var(--text-muted)" }}>Loading...</p>;
  if (!alert) return <p style={{ color: "var(--red)" }}>Alert not found</p>;

  return (
    <div>
      <button
        onClick={() => navigate("/alerts")}
        style={{ background: "transparent", color: "var(--text-muted)", display: "flex", alignItems: "center", gap: 6, marginBottom: 20 }}
      >
        <ArrowLeft size={14} /> Back to Alerts
      </button>

      <div style={{ display: "flex", alignItems: "center", gap: 12, marginBottom: 24 }}>
        <SeverityBadge severity={alert.severity} />
        <h1 style={{ fontSize: 20, fontWeight: 700 }}>{alert.rule.replace(/_/g, " ")}</h1>
        <StatusBadge status={alert.status} />
      </div>

      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 16, marginBottom: 16 }}>
        <Card title="Details">
          <dl style={{ display: "grid", gridTemplateColumns: "auto 1fr", gap: "8px 16px", fontSize: 13 }}>
            <dt style={{ color: "var(--text-muted)" }}>User</dt><dd>{alert.username ?? "—"}</dd>
            <dt style={{ color: "var(--text-muted)" }}>IP</dt><dd>{alert.ip_address ?? "—"}</dd>
            <dt style={{ color: "var(--text-muted)" }}>Time</dt><dd>{format(new Date(alert.timestamp), "PPpp")}</dd>
            {alert.resolved_at && (
              <><dt style={{ color: "var(--text-muted)" }}>Resolved</dt><dd>{format(new Date(alert.resolved_at), "PPpp")}</dd></>
            )}
          </dl>
          <p style={{ marginTop: 16, fontSize: 13, color: "var(--text-muted)", lineHeight: 1.6 }}>{alert.description}</p>
        </Card>

        <Card title="Response Actions">
          <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
            <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
              {["open", "investigating", "resolved"].map(s => (
                <button
                  key={s}
                  disabled={alert.status === s || busy}
                  onClick={() => updateStatus(s)}
                  style={{ background: alert.status === s ? "var(--primary)" : "var(--surface2)", color: "var(--text)", textTransform: "capitalize" }}
                >
                  {s}
                </button>
              ))}
            </div>
            <hr style={{ border: "none", borderTop: "1px solid var(--border)", margin: "4px 0" }} />
            {alert.ip_address && (
              <button
                onClick={blockIp}
                disabled={busy}
                style={{ background: "#ef444422", color: "#ef4444", display: "flex", alignItems: "center", gap: 6, border: "1px solid #ef444444" }}
              >
                <Ban size={14} /> Block IP {alert.ip_address}
              </button>
            )}
            {alert.username && (
              <button
                onClick={markSuspicious}
                disabled={busy}
                style={{ background: "#f9731622", color: "#f97316", display: "flex", alignItems: "center", gap: 6, border: "1px solid #f9731644" }}
              >
                <UserX size={14} /> Mark {alert.username} Suspicious
              </button>
            )}
            <button
              onClick={() => setTicketForm(f => ({ ...f, open: true }))}
              disabled={busy}
              style={{ background: "#6366f122", color: "var(--primary)", display: "flex", alignItems: "center", gap: 6, border: "1px solid #6366f144" }}
            >
              <Ticket size={14} /> Open Incident Ticket
            </button>
          </div>

          {actionMsg && (
            <p style={{ marginTop: 12, fontSize: 12, color: "var(--green)", background: "#22c55e11", padding: "6px 10px", borderRadius: 4 }}>
              {actionMsg}
            </p>
          )}

          {ticketForm.open && (
            <div style={{ marginTop: 12, display: "flex", flexDirection: "column", gap: 8 }}>
              <input
                placeholder="Title"
                value={ticketForm.title}
                onChange={e => setTicketForm(f => ({ ...f, title: e.target.value }))}
                style={{ width: "100%" }}
              />
              <textarea
                placeholder="Description"
                rows={3}
                value={ticketForm.description}
                onChange={e => setTicketForm(f => ({ ...f, description: e.target.value }))}
                style={{ width: "100%", resize: "vertical" }}
              />
              <select
                value={ticketForm.severity}
                onChange={e => setTicketForm(f => ({ ...f, severity: e.target.value }))}
              >
                {["low", "medium", "high", "critical"].map(s => <option key={s} value={s}>{s}</option>)}
              </select>
              <div style={{ display: "flex", gap: 8 }}>
                <button onClick={openTicket} disabled={busy || !ticketForm.title} style={{ background: "var(--primary)", color: "white" }}>Submit</button>
                <button onClick={() => setTicketForm(f => ({ ...f, open: false }))} style={{ background: "var(--surface2)", color: "var(--text-muted)" }}>Cancel</button>
              </div>
            </div>
          )}
        </Card>
      </div>

      {alert.response_actions && alert.response_actions.length > 0 && (
        <Card title="Action History">
          <table>
            <thead><tr><th>Action</th><th>Details</th><th>Time</th></tr></thead>
            <tbody>
              {alert.response_actions.map((a, i) => (
                <tr key={i}>
                  <td style={{ fontFamily: "monospace", fontSize: 12 }}>{a.action}</td>
                  <td style={{ fontSize: 12 }}>{a.ip ?? a.username ?? a.ticket_id ?? "—"}</td>
                  <td style={{ fontSize: 12, color: "var(--text-muted)" }}>{a.at ? format(new Date(a.at), "HH:mm:ss") : "—"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </Card>
      )}
    </div>
  );
}
