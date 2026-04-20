const colors: Record<string, string> = {
  critical: "#ef4444",
  high: "#f97316",
  medium: "#eab308",
  low: "#22c55e",
};

export default function SeverityBadge({ severity }: { severity: string }) {
  const color = colors[severity] ?? "#8892b0";
  return (
    <span style={{
      display: "inline-block",
      padding: "2px 8px",
      borderRadius: 4,
      fontSize: 11,
      fontWeight: 700,
      letterSpacing: "0.04em",
      textTransform: "uppercase",
      background: color + "22",
      color,
      border: `1px solid ${color}44`,
    }}>
      {severity}
    </span>
  );
}
