// Brand palette — "확인 도장" (verification seal) concept: CallSafe's whole job is stamping a
// verdict onto something uncertain, so the palette comes from Korean official-document/ink-seal
// culture (paper, ink, ledger-green, seal-red) instead of a generic warm/teal scheme.
//
// `ledger` carries everyday interactivity (buttons, nav, links, the protection hero) — it's the
// "this is being watched over" color. `seal` is spent sparingly, on the stamp motif itself and
// the moments that most deserve it, so it stays distinct from the `danger` semantic red instead
// of colliding with it on every button.
export const C = {
  paper: "#EFEAE1",
  paperDark: "#E4DDCF",
  ink: "#2B2621",
  inkMid: "#5A5148",
  inkMuted: "#7A7266",
  card: "#FFFFFF",
  line: "#DDD4C4",
  lineDark: "#C7BBA3",

  ledger: "#1F4E42",
  ledgerDark: "#163A31",
  ledgerLight: "#E4EEE9",
  ledgerMid: "#3D7A69",

  seal: "#B7391F",
  sealDark: "#8C2A15",
  sealLight: "#F6E4DD",
};

// Semantic — its own family, deliberately not derived from the brand palette above.
export const SEM = {
  danger: { label: "위험", bg: "#FBEDE8", text: "#8C2A12", chip: "#F0C4B4", dot: "#C4401F", bar: "#D65F3C" },
  caution: { label: "주의", bg: "#FBF1DE", text: "#7A4A0A", chip: "#EBCE95", dot: "#C68A1E", bar: "#D9A438" },
  safe: { label: "안전", bg: "#EAF2ED", text: "#1F4E42", chip: "#B9D6C8", dot: "#2C6B57", bar: "#3D8A71" },
} as const;

export type Sem = keyof typeof SEM;

export const FONT = "'Noto Sans KR', sans-serif";
export const DISPLAY_FONT = "'Noto Serif KR', serif";
