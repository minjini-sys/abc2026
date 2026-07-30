import { Link, useLocation } from "react-router";
import { Shield, Clock, Users, Bell } from "lucide-react";
import { C, SEM, FONT, type Sem } from "../lib/tokens";

export function StatusBar({ light = false }: { light?: boolean }) {
  const fg = light ? "rgba(255,255,255,0.8)" : C.ink;
  return (
    <div className="flex items-center justify-between" style={{ padding: "10px 20px 4px", color: fg, fontSize: 12 }}>
      <span style={{ fontWeight: 700 }}>9:41</span>
      <div style={{ display: "flex", gap: 6, alignItems: "center" }}>
        <svg width="16" height="11" viewBox="0 0 16 11" fill={fg}>
          <rect x="0" y="5.5" width="2.5" height="5.5" rx="0.4" />
          <rect x="4" y="3.5" width="2.5" height="7.5" rx="0.4" />
          <rect x="8" y="1.5" width="2.5" height="9.5" rx="0.4" />
          <rect x="12" y="0" width="2.5" height="11" rx="0.4" opacity="0.3" />
        </svg>
        <svg width="22" height="11" viewBox="0 0 22 11" fill="none">
          <rect x="0.5" y="0.5" width="17" height="10" rx="2" stroke={fg} strokeWidth="1.1" />
          <rect x="18.5" y="3.5" width="2" height="4" rx="1" fill={fg} />
          <rect x="2" y="2.5" width="12" height="6" rx="1" fill={fg} />
        </svg>
      </div>
    </div>
  );
}

const NAV_TABS = [
  { id: "home", Icon: Shield, label: "홈", to: "/home" },
  { id: "history", Icon: Clock, label: "기록", to: "/history" },
  { id: "family", Icon: Users, label: "가족", to: "/family" },
  { id: "settings", Icon: Bell, label: "설정", to: "/settings" },
] as const;

export function NavBar() {
  const { pathname } = useLocation();
  return (
    <div style={{ display: "flex", borderTop: `1px solid ${C.line}`, background: C.card, paddingBottom: 10 }}>
      {NAV_TABS.map(({ id, Icon, label, to }) => {
        const on = pathname.startsWith(to);
        return (
          <Link
            key={id}
            to={to}
            style={{ flex: 1, display: "flex", flexDirection: "column", alignItems: "center", paddingTop: 10, gap: 3, color: on ? C.ledger : C.inkMuted, textDecoration: "none" }}
          >
            <Icon size={22} strokeWidth={on ? 2.5 : 1.8} />
            <span style={{ fontSize: 11, fontWeight: on ? 700 : 400 }}>{label}</span>
          </Link>
        );
      })}
    </div>
  );
}

export function Chip({ type }: { type: Sem }) {
  const s = SEM[type];
  return (
    <span style={{ display: "inline-flex", alignItems: "center", gap: 4, padding: "3px 10px", borderRadius: 100, background: s.chip, color: s.text, fontSize: 12, fontWeight: 700, whiteSpace: "nowrap" }}>
      <span style={{ width: 6, height: 6, borderRadius: "50%", background: s.dot, display: "inline-block" }} />
      {s.label}
    </span>
  );
}

export function Btn({
  label,
  variant = "primary",
  icon,
  onClick,
}: {
  label: string;
  variant?: "primary" | "secondary" | "ghost" | "danger" | "seal";
  icon?: React.ReactNode;
  onClick?: () => void;
}) {
  const styles: Record<string, React.CSSProperties> = {
    primary: { background: C.ledger, color: "#fff", border: "none" },
    seal: { background: C.seal, color: "#fff", border: "none" },
    secondary: { background: C.card, color: C.ink, border: `1.5px solid ${C.line}` },
    ghost: { background: "transparent", color: C.inkMuted, border: "none" },
    danger: { background: SEM.danger.text, color: "#fff", border: "none" },
  };
  return (
    <button
      onClick={onClick}
      style={{
        width: "100%",
        height: 60,
        borderRadius: 14,
        fontSize: 17,
        fontWeight: 700,
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        gap: 8,
        cursor: "pointer",
        fontFamily: "inherit",
        ...styles[variant],
      }}
    >
      {icon}
      {label}
    </button>
  );
}

// Full-height mobile screen shell — real app viewport, no fake phone bezel.
export function Screen({ children, background = C.paper }: { children: React.ReactNode; background?: string }) {
  return (
    <div style={{ minHeight: "100vh", display: "flex", flexDirection: "column", background, fontFamily: FONT }}>
      {children}
    </div>
  );
}
