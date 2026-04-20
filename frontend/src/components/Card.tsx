import { ReactNode } from "react";

interface Props {
  title?: string;
  children: ReactNode;
  style?: React.CSSProperties;
}

export default function Card({ title, children, style }: Props) {
  return (
    <div style={{
      background: "var(--surface)",
      border: "1px solid var(--border)",
      borderRadius: "var(--radius)",
      padding: 20,
      ...style,
    }}>
      {title && (
        <h3 style={{ fontSize: 13, fontWeight: 600, color: "var(--text-muted)", marginBottom: 16, textTransform: "uppercase", letterSpacing: "0.05em" }}>
          {title}
        </h3>
      )}
      {children}
    </div>
  );
}
