import { useNavigate } from "react-router";
import { MessageSquare, Image, PhoneCall, ChevronRight, Shield } from "lucide-react";
import { C, SEM, DISPLAY_FONT } from "../lib/tokens";
import { Screen, StatusBar, NavBar } from "../components/shared";

const PERMISSIONS = [
  { Icon: MessageSquare, label: "문자 메시지 확인" },
  { Icon: Image, label: "캡처 화면 자동 확인" },
  { Icon: PhoneCall, label: "전화 수신 확인" },
];

export default function Settings() {
  const navigate = useNavigate();

  return (
    <Screen>
      <StatusBar />

      <div style={{ padding: "6px 24px 14px" }}>
        <h2 style={{ fontSize: 24, fontWeight: 700, color: C.ink, fontFamily: DISPLAY_FONT }}>설정</h2>
      </div>

      <div style={{ padding: "0 24px", display: "flex", flexDirection: "column", gap: 12, flex: 1 }}>
        <div style={{ background: C.card, border: `1px solid ${C.line}`, borderRadius: 18, overflow: "hidden" }}>
          <div style={{ padding: "13px 18px", borderBottom: `1px solid ${C.line}` }}>
            <p style={{ fontSize: 15, fontWeight: 700, color: C.ink }}>허용된 권한</p>
          </div>
          {PERMISSIONS.map(({ Icon, label }, i) => (
            <div key={label} style={{ display: "flex", alignItems: "center", gap: 12, padding: "14px 18px", borderBottom: i < PERMISSIONS.length - 1 ? `1px solid ${C.line}` : "none" }}>
              <div style={{ width: 36, height: 36, borderRadius: 10, background: C.ledgerLight, display: "flex", alignItems: "center", justifyContent: "center", flexShrink: 0 }}>
                <Icon size={18} color={C.ledger} />
              </div>
              <p style={{ flex: 1, fontSize: 16, color: C.ink }}>{label}</p>
              <span style={{ fontSize: 13, color: SEM.safe.text, fontWeight: 700 }}>허용됨</span>
            </div>
          ))}
        </div>

        <button
          onClick={() => navigate("/onboarding")}
          style={{ display: "flex", alignItems: "center", gap: 12, padding: "16px 18px", background: C.card, border: `1px solid ${C.line}`, borderRadius: 18, cursor: "pointer", fontFamily: "inherit", textAlign: "left" }}
        >
          <p style={{ flex: 1, fontSize: 16, fontWeight: 600, color: C.ink }}>권한 설명 다시 보기</p>
          <ChevronRight size={17} color={C.lineDark} />
        </button>

        <div style={{ marginTop: "auto", paddingBottom: 24, display: "flex", flexDirection: "column", alignItems: "center", gap: 8 }}>
          <div style={{ width: 44, height: 44, borderRadius: "50%", background: C.ledgerLight, display: "flex", alignItems: "center", justifyContent: "center" }}>
            <Shield size={20} color={C.ledger} />
          </div>
          <p style={{ fontSize: 14, fontWeight: 700, color: C.ink }}>콜세이프</p>
          <p style={{ fontSize: 12, color: C.inkMuted }}>v0.1.0 · 한신대 ABC 해커톤 2026</p>
        </div>
      </div>

      <div style={{ flex: "0 0 8px" }} />
      <NavBar />
    </Screen>
  );
}
