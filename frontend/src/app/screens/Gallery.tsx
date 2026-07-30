// Static design-reference gallery — mirrors the original Figma Make export.
// Kept at /gallery for the paper/demo video; the real app lives in the routed screens.
import { Shield } from "lucide-react";
import { FONT, DISPLAY_FONT } from "../lib/tokens";
import Onboarding from "./Onboarding";
import Home from "./Home";
import CallWarning from "./CallWarning";
import Verdict from "./Verdict";
import Family from "./Family";
import History from "./History";
import { MemoryRouter } from "react-router";

function Phone({ children, label }: { children: React.ReactNode; label: string }) {
  return (
    <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 14, flexShrink: 0 }}>
      <p style={{ fontSize: 11, color: "#8A7F6D", fontWeight: 700, letterSpacing: "0.1em", fontFamily: "monospace" }}>{label}</p>
      <div
        style={{
          width: 375,
          height: 812,
          background: "#1C1712",
          borderRadius: 48,
          padding: 10,
          boxShadow: "0 0 0 1px #100D0A, 0 24px 64px rgba(0,0,0,0.6), 0 8px 20px rgba(0,0,0,0.4)",
          flexShrink: 0,
        }}
      >
        <div style={{ width: "100%", height: "100%", borderRadius: 40, overflow: "hidden", background: "#EFEAE1", position: "relative" }}>
          <div style={{ position: "absolute", top: 0, left: "50%", transform: "translateX(-50%)", width: 120, height: 28, background: "#1C1712", borderBottomLeftRadius: 16, borderBottomRightRadius: 16, zIndex: 10 }} />
          {/* Each routed screen assumes full-page height; MemoryRouter isolates it inside the phone frame */}
          <MemoryRouter>{children}</MemoryRouter>
        </div>
      </div>
    </div>
  );
}

function DesignSystemHeader() {
  const brand = [
    { n: "종이(Paper)", h: "#EFEAE1", r: "Background" },
    { n: "먹(Ink)", h: "#2B2621", r: "Foreground" },
    { n: "인주(Seal)", h: "#B7391F", r: "Signature accent — 도장 모티프 전용" },
    { n: "장부(Ledger)", h: "#1F4E42", r: "Primary — 버튼·내비·보호 카드" },
    { n: "라이트 장부", h: "#E4EEE9", r: "Surface" },
    { n: "라인", h: "#DDD4C4", r: "Divider" },
  ];
  const sem2 = [
    { n: "위험", t: "#8C2A12", b: "#FBEDE8", c: "#F0C4B4" },
    { n: "주의", t: "#7A4A0A", b: "#FBF1DE", c: "#EBCE95" },
    { n: "안전", t: "#1F4E42", b: "#EAF2ED", c: "#B9D6C8" },
  ];
  const type = [
    { px: 26, w: 700, l: "화면 제목 — 스크린 H1", f: DISPLAY_FONT, tag: "Noto Serif KR" },
    { px: 21, w: 700, l: "섹션 헤드 — H2", f: DISPLAY_FONT, tag: "Noto Serif KR" },
    { px: 18, w: 700, l: "강조 본문 — 버튼, 라벨", f: FONT, tag: "Noto Sans KR" },
    { px: 17, w: 400, l: "본문 — 기본 (최소 17px)", f: FONT, tag: "Noto Sans KR" },
    { px: 15, w: 400, l: "보조 설명 — 서브카피", f: FONT, tag: "Noto Sans KR" },
    { px: 13, w: 400, l: "캡션 — 타임스탬프", f: FONT, tag: "Noto Sans KR" },
  ];

  return (
    <div style={{ maxWidth: 1100, margin: "0 auto", padding: "56px 48px 40px", fontFamily: FONT }}>
      <div style={{ display: "inline-flex", alignItems: "center", gap: 6, padding: "5px 12px", borderRadius: 100, background: "rgba(183,57,31,0.18)", border: "1px solid rgba(183,57,31,0.35)", marginBottom: 18 }}>
        <Shield size={12} color="#D9714F" />
        <span style={{ fontSize: 11, color: "#D9714F", fontWeight: 700, letterSpacing: "0.1em" }}>CALLSAFE · UI 갤러리</span>
      </div>

      <h1 style={{ fontSize: 40, fontWeight: 700, color: "#F3EEE6", lineHeight: 1.2, marginBottom: 10, fontFamily: DISPLAY_FONT }}>
        확인 도장 — 디자인 시스템
      </h1>
      <p style={{ fontSize: 16, color: "#A99C89", maxWidth: 560, lineHeight: 1.7 }}>
        60대 이상 고령층을 위한 보이스피싱 차단 앱. "이게 진짜인지 확인해서 도장 찍어준다"는
        콜세이프의 역할 자체를, 공문서·인주 도장에서 가져온 톤으로 표현했어요.
      </p>

      <div style={{ height: 1, background: "rgba(255,255,255,0.06)", margin: "36px 0" }} />

      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr 1fr", gap: 40 }}>
        <div>
          <p style={{ fontSize: 10, color: "#8A7F6D", fontWeight: 700, letterSpacing: "0.14em", marginBottom: 16 }}>BRAND PALETTE</p>
          <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
            {brand.map(({ n, h, r }) => (
              <div key={h} style={{ display: "flex", alignItems: "center", gap: 12 }}>
                <div style={{ width: 36, height: 36, borderRadius: 10, background: h, flexShrink: 0, boxShadow: "0 2px 8px rgba(0,0,0,0.25)", border: h === "#EFEAE1" ? "1px solid rgba(255,255,255,0.12)" : "none" }} />
                <div>
                  <p style={{ fontSize: 14, color: "#F0E9DC", fontWeight: 600 }}>{n}</p>
                  <p style={{ fontSize: 11, color: "#8A7F6D", fontFamily: "monospace" }}>{h} · {r}</p>
                </div>
              </div>
            ))}
          </div>
        </div>

        <div>
          <p style={{ fontSize: 10, color: "#8A7F6D", fontWeight: 700, letterSpacing: "0.14em", marginBottom: 16 }}>SEMANTIC — 신호등 (브랜드와 분리)</p>
          <div style={{ display: "flex", flexDirection: "column", gap: 10, marginBottom: 28 }}>
            {sem2.map(({ n, t, b, c }) => (
              <div key={n} style={{ display: "flex", alignItems: "center", gap: 12 }}>
                <div style={{ width: 36, height: 36, borderRadius: 10, background: b, flexShrink: 0, display: "flex", alignItems: "center", justifyContent: "center" }}>
                  <div style={{ width: 16, height: 16, borderRadius: "50%", background: c, border: `2px solid ${t}` }} />
                </div>
                <div>
                  <p style={{ fontSize: 14, color: "#F0E9DC", fontWeight: 600 }}>{n}</p>
                  <p style={{ fontSize: 11, color: "#8A7F6D", fontFamily: "monospace" }}>{t} / bg {b}</p>
                </div>
              </div>
            ))}
          </div>

          <p style={{ fontSize: 10, color: "#8A7F6D", fontWeight: 700, letterSpacing: "0.14em", marginBottom: 12 }}>시그니처</p>
          <div style={{ background: "rgba(183,57,31,0.12)", border: "1px solid rgba(183,57,31,0.28)", borderRadius: 12, padding: "14px 16px" }}>
            <p style={{ fontSize: 13, color: "#C9A38E", lineHeight: 1.7 }}>
              판정 화면의 도장(印) — 살짝 비뚤어진 원형 인장에 판정 색이 그대로 찍힘. 인주색은
              도장 모티프와 위험 CTA에만 아껴 쓰고, 나머지 인터랙션은 장부색이 맡아요.
            </p>
          </div>
        </div>

        <div>
          <p style={{ fontSize: 10, color: "#8A7F6D", fontWeight: 700, letterSpacing: "0.14em", marginBottom: 16 }}>TYPOGRAPHY — 제목 Noto Serif KR · 본문 Noto Sans KR</p>
          <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
            {type.map(({ px, w, l, f, tag }) => (
              <div key={l} style={{ display: "flex", alignItems: "center", gap: 12 }}>
                <span style={{ fontSize: Math.round(px * 0.68), fontWeight: w, color: "#F0E9DC", minWidth: 28, lineHeight: 1, fontFamily: f }}>Aa</span>
                <div>
                  <p style={{ fontSize: 13, color: "#A99C89" }}>{l}</p>
                  <p style={{ fontSize: 11, color: "#8A7F6D", fontFamily: "monospace" }}>{px}px · {w} · {tag}</p>
                </div>
              </div>
            ))}
          </div>
          <div style={{ marginTop: 20, background: "rgba(255,255,255,0.04)", border: "1px solid rgba(255,255,255,0.07)", borderRadius: 10, padding: "12px 14px" }}>
            <p style={{ fontSize: 11, color: "#8A7F6D", lineHeight: 1.6 }}>접근성: 본문 최소 17px · 강조 24px+ · 버튼 터치 영역 60px · AA 대비 충족</p>
          </div>
        </div>
      </div>
    </div>
  );
}

const SCREENS = [
  { label: "01 · 권한 요청", initial: "/onboarding", el: <Onboarding /> },
  { label: "02 · 홈 대시보드", initial: "/home", el: <Home /> },
  { label: "03 · 전화 수신 경고", initial: "/call-warning", el: <CallWarning /> },
  { label: "04 · 판정 결과", initial: "/verdict", el: <Verdict /> },
  { label: "05 · 가족 보호자", initial: "/family", el: <Family /> },
  { label: "06 · 확인 기록", initial: "/history", el: <History /> },
];

export default function Gallery() {
  return (
    <div style={{ minHeight: "100vh", background: "#100D0A", fontFamily: FONT }}>
      <DesignSystemHeader />
      <div style={{ height: 1, background: "rgba(255,255,255,0.05)", margin: "0 48px 48px" }} />
      <div style={{ display: "flex", gap: 32, padding: "0 48px 40px", overflowX: "auto" }}>
        {SCREENS.slice(0, 3).map(({ label, el }) => (
          <Phone key={label} label={label}>{el}</Phone>
        ))}
      </div>
      <div style={{ display: "flex", gap: 32, padding: "0 48px 72px", overflowX: "auto" }}>
        {SCREENS.slice(3).map(({ label, el }) => (
          <Phone key={label} label={label}>{el}</Phone>
        ))}
      </div>
    </div>
  );
}
