const colors: Record<string, string> = {
  open: "#ef4444",
  investigating: "#eab308",
  resolved: "#22c55e",
};

export default function StatusBadge({ status }: { status: string }) {
  const color = colors[status] ?? "#8892b0";
  return (
    <span style={{
      display: "inline-block",
      padding: "2px 8px",
      borderRadius: 4,
      fontSize: 11,
      fontWeight: 600,
      textTransform: "capitalize",
      background: color + "22",
      color,
      border: `1px solid ${color}44`,
    }}>
      {status}
    </span>
  );
}
