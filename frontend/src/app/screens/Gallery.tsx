// Static design-reference gallery — mirrors the original Figma Make export.
// Kept at /gallery for the paper/demo video; the real app lives in the routed screens.
import { Shield } from "lucide-react";
import { FONT } from "../lib/tokens";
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
      <p style={{ fontSize: 11, color: "#5A6478", fontWeight: 700, letterSpacing: "0.1em", fontFamily: "monospace" }}>{label}</p>
      <div
        style={{
          width: 375,
          height: 812,
          background: "#141B26",
          borderRadius: 48,
          padding: 10,
          boxShadow: "0 0 0 1px #0D131D, 0 24px 64px rgba(0,0,0,0.6), 0 8px 20px rgba(0,0,0,0.4)",
          flexShrink: 0,
        }}
      >
        <div style={{ width: "100%", height: "100%", borderRadius: 40, overflow: "hidden", background: "#F5F3EF", position: "relative" }}>
          <div style={{ position: "absolute", top: 0, left: "50%", transform: "translateX(-50%)", width: 120, height: 28, background: "#141B26", borderBottomLeftRadius: 16, borderBottomRightRadius: 16, zIndex: 10 }} />
          {/* Each routed screen assumes full-page height; MemoryRouter isolates it inside the phone frame */}
          <MemoryRouter>{children}</MemoryRouter>
        </div>
      </div>
    </div>
  );
}

function DesignSystemHeader() {
  const brand = [
    { n: "콜세이프 틸", h: "#1B6E8C", r: "Primary" },
    { n: "틸 다크", h: "#124E65", r: "Primary Dark" },
    { n: "라이트 틸", h: "#E8F4F9", r: "Surface" },
    { n: "워밍 화이트", h: "#F5F3EF", r: "Background" },
    { n: "미드 그레이", h: "#4A4A52", r: "Body text" },
    { n: "니어 블랙", h: "#1A1A1C", r: "Foreground" },
  ];
  const sem2 = [
    { n: "위험", t: "#991B1B", b: "#FEF2F2", c: "#FECACA" },
    { n: "주의", t: "#92400E", b: "#FFFBEB", c: "#FDE68A" },
    { n: "안전", t: "#065F46", b: "#ECFDF5", c: "#A7F3D0" },
  ];
  const type = [
    { px: 26, w: 800, l: "화면 제목 — 스크린 H1" },
    { px: 21, w: 800, l: "섹션 헤드 — H2" },
    { px: 18, w: 700, l: "강조 본문 — 버튼, 라벨" },
    { px: 17, w: 400, l: "본문 — 기본 (최소 17px)" },
    { px: 15, w: 400, l: "보조 설명 — 서브카피" },
    { px: 13, w: 400, l: "캡션 — 타임스탬프" },
  ];

  return (
    <div style={{ maxWidth: 1100, margin: "0 auto", padding: "56px 48px 40px", fontFamily: FONT }}>
      <div style={{ display: "inline-flex", alignItems: "center", gap: 6, padding: "5px 12px", borderRadius: 100, background: "rgba(27,110,140,0.15)", border: "1px solid rgba(27,110,140,0.3)", marginBottom: 18 }}>
        <Shield size={12} color="#4A9EB5" />
        <span style={{ fontSize: 11, color: "#4A9EB5", fontWeight: 700, letterSpacing: "0.1em" }}>CALLSAFE · UI 갤러리</span>
      </div>

      <h1 style={{ fontSize: 40, fontWeight: 800, color: "#F1F5F9", lineHeight: 1.2, marginBottom: 10 }}>디자인 시스템</h1>
      <p style={{ fontSize: 16, color: "#94A3B8", maxWidth: 500, lineHeight: 1.7 }}>
        60대 이상 고령층을 위한 보이스피싱 차단 앱. 차분하고 신뢰감 있는 휴머니스트 톤으로 설계했어요.
      </p>

      <div style={{ height: 1, background: "rgba(255,255,255,0.06)", margin: "36px 0" }} />

      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr 1fr", gap: 40 }}>
        <div>
          <p style={{ fontSize: 10, color: "#475569", fontWeight: 700, letterSpacing: "0.14em", marginBottom: 16 }}>BRAND PALETTE</p>
          <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
            {brand.map(({ n, h, r }) => (
              <div key={h} style={{ display: "flex", alignItems: "center", gap: 12 }}>
                <div style={{ width: 36, height: 36, borderRadius: 10, background: h, flexShrink: 0, boxShadow: "0 2px 8px rgba(0,0,0,0.25)", border: h === "#F5F3EF" ? "1px solid rgba(255,255,255,0.12)" : "none" }} />
                <div>
                  <p style={{ fontSize: 14, color: "#E2E8F0", fontWeight: 600 }}>{n}</p>
                  <p style={{ fontSize: 11, color: "#475569", fontFamily: "monospace" }}>{h} · {r}</p>
                </div>
              </div>
            ))}
          </div>
        </div>

        <div>
          <p style={{ fontSize: 10, color: "#475569", fontWeight: 700, letterSpacing: "0.14em", marginBottom: 16 }}>SEMANTIC — 신호등 (브랜드와 분리)</p>
          <div style={{ display: "flex", flexDirection: "column", gap: 10, marginBottom: 28 }}>
            {sem2.map(({ n, t, b, c }) => (
              <div key={n} style={{ display: "flex", alignItems: "center", gap: 12 }}>
                <div style={{ width: 36, height: 36, borderRadius: 10, background: b, flexShrink: 0, display: "flex", alignItems: "center", justifyContent: "center" }}>
                  <div style={{ width: 16, height: 16, borderRadius: "50%", background: c, border: `2px solid ${t}` }} />
                </div>
                <div>
                  <p style={{ fontSize: 14, color: "#E2E8F0", fontWeight: 600 }}>{n}</p>
                  <p style={{ fontSize: 11, color: "#475569", fontFamily: "monospace" }}>{t} / bg {b}</p>
                </div>
              </div>
            ))}
          </div>

          <p style={{ fontSize: 10, color: "#475569", fontWeight: 700, letterSpacing: "0.14em", marginBottom: 12 }}>레이아웃 콘셉트</p>
          <div style={{ background: "rgba(27,110,140,0.1)", border: "1px solid rgba(27,110,140,0.22)", borderRadius: 12, padding: "14px 16px" }}>
            <p style={{ fontSize: 13, color: "#94A3B8", lineHeight: 1.7 }}>
              정보 밀도는 낮게, 여백은 넉넉하게. 카드 구분은 얇은 1px 선과 배경색 차이로만. 경고 색상은 배경 옅게·텍스트만 강하게 써서 흥분 없이 전달해요.
            </p>
          </div>
        </div>

        <div>
          <p style={{ fontSize: 10, color: "#475569", fontWeight: 700, letterSpacing: "0.14em", marginBottom: 16 }}>TYPOGRAPHY — Noto Sans KR</p>
          <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
            {type.map(({ px, w, l }) => (
              <div key={l} style={{ display: "flex", alignItems: "center", gap: 12 }}>
                <span style={{ fontSize: Math.round(px * 0.68), fontWeight: w, color: "#E2E8F0", minWidth: 28, lineHeight: 1 }}>Aa</span>
                <div>
                  <p style={{ fontSize: 13, color: "#94A3B8" }}>{l}</p>
                  <p style={{ fontSize: 11, color: "#475569", fontFamily: "monospace" }}>{px}px · {w}</p>
                </div>
              </div>
            ))}
          </div>
          <div style={{ marginTop: 20, background: "rgba(255,255,255,0.04)", border: "1px solid rgba(255,255,255,0.07)", borderRadius: 10, padding: "12px 14px" }}>
            <p style={{ fontSize: 11, color: "#64748B", lineHeight: 1.6 }}>접근성: 본문 최소 17px · 강조 24px+ · 버튼 터치 영역 60px · AA 대비 충족</p>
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
    <div style={{ minHeight: "100vh", background: "#070C14", fontFamily: FONT }}>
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
