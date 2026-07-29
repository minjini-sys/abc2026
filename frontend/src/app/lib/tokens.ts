// Brand palette
export const C = {
  teal: "#1B6E8C",
  tealDark: "#124E65",
  tealLight: "#E8F4F9",
  tealMid: "#4A9EB5",
  warm: "#F5F3EF",
  card: "#FFFFFF",
  near: "#1A1A1C",
  mid: "#4A4A52",
  muted: "#6B7280",
  line: "#E2DED8",
  lineDark: "#C8C4BE",
};

// Semantic — intentionally NOT from brand palette
export const SEM = {
  danger: { label: "위험", bg: "#FEF2F2", text: "#991B1B", chip: "#FECACA", dot: "#EF4444", bar: "#F87171" },
  caution: { label: "주의", bg: "#FFFBEB", text: "#92400E", chip: "#FDE68A", dot: "#F59E0B", bar: "#FCD34D" },
  safe: { label: "안전", bg: "#ECFDF5", text: "#065F46", chip: "#A7F3D0", dot: "#10B981", bar: "#34D399" },
} as const;

export type Sem = keyof typeof SEM;

export const FONT = "'Noto Sans KR', sans-serif";
