import { useEffect, useState } from "react";
import { alertsApi, Stats } from "../services/api";
import Card from "../components/Card";
import { AlertTriangle, Shield, Activity, Ban } from "lucide-react";
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell, PieChart, Pie, Legend,
} from "recharts";

const SEVERITY_COLORS: Record<string, string> = {
  critical: "#ef4444",
  high: "#f97316",
  medium: "#eab308",
  low: "#22c55e",
};

const RULE_LABELS: Record<string, string> = {
  brute_force: "Brute Force",
  impossible_travel: "Impossible Travel",
  sensitive_file_after_escalation: "Priv Escalation",
};

export default function Dashboard() {
  const [stats, setStats] = useState<Stats | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    alertsApi.stats().then(r => setStats(r.data)).finally(() => setLoading(false));
    const interval = setInterval(() => alertsApi.stats().then(r => setStats(r.data)), 15000);
    return () => clearInterval(interval);
  }, []);

  if (loading) return <p style={{ color: "var(--text-muted)" }}>Loading...</p>;
  if (!stats) return <p style={{ color: "var(--red)" }}>Failed to load stats</p>;

  const severityData = Object.entries(stats.alerts_by_severity).map(([k, v]) => ({
    name: k, value: v, color: SEVERITY_COLORS[k] ?? "#8892b0",
  }));
  const ruleData = Object.entries(stats.alerts_by_rule).map(([k, v]) => ({
    name: RULE_LABELS[k] ?? k, count: v,
  }));

  return (
    <div>
      <h1 style={{ fontSize: 22, fontWeight: 700, marginBottom: 24 }}>Security Overview</h1>

      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(180px, 1fr))", gap: 16, marginBottom: 24 }}>
        <StatCard icon={<Activity size={18} />} label="Total Logs" value={stats.total_logs} color="var(--blue)" />
        <StatCard icon={<AlertTriangle size={18} />} label="Open Alerts" value={stats.open_alerts} color="var(--red)" />
        <StatCard icon={<Shield size={18} />} label="Total Alerts" value={stats.total_alerts} color="var(--orange)" />
        <StatCard icon={<Ban size={18} />} label="Blocked IPs" value={stats.blocked_ips} color="var(--yellow)" />
        <StatCard icon={<AlertTriangle size={18} />} label="Suspicious Accounts" value={stats.suspicious_accounts} color="var(--primary)" />
      </div>

      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 16 }}>
        <Card title="Alerts by Rule">
          {ruleData.length === 0
            ? <p style={{ color: "var(--text-muted)", fontSize: 13 }}>No alerts yet</p>
            : (
              <ResponsiveContainer width="100%" height={200}>
                <BarChart data={ruleData}>
                  <XAxis dataKey="name" tick={{ fill: "#8892b0", fontSize: 12 }} />
                  <YAxis tick={{ fill: "#8892b0", fontSize: 12 }} />
                  <Tooltip contentStyle={{ background: "var(--surface2)", border: "1px solid var(--border)", borderRadius: 6 }} />
                  <Bar dataKey="count" fill="var(--primary)" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            )}
        </Card>

        <Card title="Alerts by Severity">
          {severityData.length === 0
            ? <p style={{ color: "var(--text-muted)", fontSize: 13 }}>No alerts yet</p>
            : (
              <ResponsiveContainer width="100%" height={200}>
                <PieChart>
                  <Pie data={severityData} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={70} label={({ name, value }) => `${name}: ${value}`} labelLine={false}>
                    {severityData.map((entry, i) => <Cell key={i} fill={entry.color} />)}
                  </Pie>
                  <Tooltip contentStyle={{ background: "var(--surface2)", border: "1px solid var(--border)" }} />
                </PieChart>
              </ResponsiveContainer>
            )}
        </Card>
      </div>
    </div>
  );
}

function StatCard({ icon, label, value, color }: { icon: React.ReactNode; label: string; value: number; color: string }) {
  return (
    <Card>
      <div style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: 10 }}>
        <span style={{ color }}>{icon}</span>
        <span style={{ fontSize: 12, color: "var(--text-muted)", fontWeight: 500 }}>{label}</span>
      </div>
      <div style={{ fontSize: 32, fontWeight: 700, color }}>{value.toLocaleString()}</div>
    </Card>
  );
}
