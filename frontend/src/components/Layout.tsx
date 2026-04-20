import { NavLink, Outlet } from "react-router-dom";
import { Shield, Bell, Search, Activity, Lock } from "lucide-react";

const nav = [
  { to: "/", icon: Activity, label: "Dashboard" },
  { to: "/alerts", icon: Bell, label: "Alerts" },
  { to: "/logs", icon: Search, label: "Log Search" },
  { to: "/response", icon: Lock, label: "Response" },
];

export default function Layout() {
  return (
    <div style={{ display: "flex", minHeight: "100vh" }}>
      <aside style={{
        width: 220, background: "var(--surface)", borderRight: "1px solid var(--border)",
        display: "flex", flexDirection: "column", padding: "20px 0",
      }}>
        <div style={{ padding: "0 20px 24px", display: "flex", alignItems: "center", gap: 10 }}>
          <Shield size={22} color="var(--primary)" />
          <span style={{ fontWeight: 700, fontSize: 16 }}>SecOps</span>
        </div>
        <nav style={{ display: "flex", flexDirection: "column", gap: 2 }}>
          {nav.map(({ to, icon: Icon, label }) => (
            <NavLink
              key={to}
              to={to}
              end={to === "/"}
              style={({ isActive }) => ({
                display: "flex", alignItems: "center", gap: 10,
                padding: "9px 20px", fontSize: 14, fontWeight: 500,
                color: isActive ? "var(--primary-hover)" : "var(--text-muted)",
                background: isActive ? "rgba(99,102,241,0.1)" : "transparent",
                borderLeft: isActive ? "2px solid var(--primary)" : "2px solid transparent",
                transition: "all 0.15s",
              })}
            >
              <Icon size={16} />
              {label}
            </NavLink>
          ))}
        </nav>
      </aside>
      <main style={{ flex: 1, padding: 28, overflowY: "auto" }}>
        <Outlet />
      </main>
    </div>
  );
}
