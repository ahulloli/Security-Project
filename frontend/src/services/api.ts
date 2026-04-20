import axios from "axios";

const BASE = import.meta.env.VITE_API_URL ?? "";

const api = axios.create({ baseURL: BASE });

export interface LogEntry {
  id: string;
  source: string;
  event_type: string;
  username: string | null;
  ip_address: string | null;
  timestamp: string;
  success: boolean | null;
  country: string | null;
  city: string | null;
  file_path: string | null;
  privilege_level: string | null;
}

export interface Alert {
  id: string;
  rule: string;
  severity: "low" | "medium" | "high" | "critical";
  username: string | null;
  ip_address: string | null;
  description: string;
  status: "open" | "investigating" | "resolved";
  timestamp: string;
  resolved_at: string | null;
  log_ids: string[] | null;
  response_actions: Record<string, string>[] | null;
}

export interface Stats {
  total_logs: number;
  total_alerts: number;
  open_alerts: number;
  blocked_ips: number;
  suspicious_accounts: number;
  alerts_by_severity: Record<string, number>;
  alerts_by_rule: Record<string, number>;
  recent_events_per_hour: Record<string, unknown>[];
}

export interface Ticket {
  id: string;
  title: string;
  description: string;
  severity: string;
  status: string;
  alert_id: string;
  created_at: string;
  updated_at: string;
}

export const logsApi = {
  ingest: (data: Partial<LogEntry> & { source: string; event_type: string }) =>
    api.post<LogEntry>("/api/logs/ingest", data),
  search: (params: Record<string, unknown>) =>
    api.post<{ results: LogEntry[]; count: number }>("/api/logs/search", params),
};

export const alertsApi = {
  list: (status?: string) =>
    api.get<Alert[]>("/api/alerts", { params: status ? { status } : {} }),
  get: (id: string) => api.get<Alert>(`/api/alerts/${id}`),
  updateStatus: (id: string, status: string) =>
    api.patch<Alert>(`/api/alerts/${id}/status`, { status }),
  stats: () => api.get<Stats>("/api/alerts/stats/summary"),
  blockIp: (ip_address: string, reason: string, alert_id?: string) =>
    api.post("/api/alerts/actions/block-ip", { ip_address, reason, alert_id }),
  markSuspicious: (username: string, reason: string, alert_id?: string) =>
    api.post("/api/alerts/actions/mark-suspicious", { username, reason, alert_id }),
  openTicket: (data: { title: string; description: string; severity: string; alert_id: string }) =>
    api.post<Ticket>("/api/alerts/actions/open-ticket", data),
  listBlockedIps: () => api.get("/api/alerts/actions/blocked-ips"),
  listSuspicious: () => api.get("/api/alerts/actions/suspicious-accounts"),
  listTickets: () => api.get<Ticket[]>("/api/alerts/actions/tickets"),
};
