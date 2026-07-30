import { useState } from "react";
import { CheckCircle2, Plus } from "lucide-react";
import { C, SEM, DISPLAY_FONT } from "../lib/tokens";
import { Screen, StatusBar, NavBar } from "../components/shared";

function Toggle({ on, onToggle }: { on: boolean; onToggle: () => void }) {
  return (
    <button
      onClick={onToggle}
      aria-label={on ? "끄기" : "켜기"}
      style={{
        width: 50,
        height: 28,
        borderRadius: 14,
        border: "none",
        cursor: "pointer",
        background: on ? C.ledger : C.lineDark,
        display: "flex",
        alignItems: "center",
        justifyContent: on ? "flex-end" : "flex-start",
        padding: 3,
        transition: "background 0.2s",
        flexShrink: 0,
      }}
    >
      <div style={{ width: 22, height: 22, borderRadius: "50%", background: "#fff", boxShadow: "0 1px 4px rgba(0,0,0,0.22)" }} />
    </button>
  );
}

export default function Family() {
  const [immediate, setImmediate] = useState(true);
  const [weekly, setWeekly] = useState(true);

  return (
    <Screen>
      <StatusBar />

      <div style={{ padding: "6px 24px 14px" }}>
        <h2 style={{ fontSize: 24, fontWeight: 700, color: C.ink, fontFamily: DISPLAY_FONT }}>가족 보호</h2>
        <p style={{ fontSize: 16, color: C.inkMuted, marginTop: 3 }}>가족과 함께 더 안전하게 지켜요</p>
      </div>

      <div style={{ padding: "0 24px", display: "flex", flexDirection: "column", gap: 12, flex: 1 }}>
        <div style={{ background: C.card, border: `1px solid ${C.line}`, borderRadius: 18, overflow: "hidden" }}>
          <div style={{ background: C.ledgerLight, padding: "9px 18px", display: "flex", alignItems: "center", gap: 6, borderBottom: `1px solid rgba(31,78,66,0.14)` }}>
            <CheckCircle2 size={14} color={C.ledger} />
            <p style={{ fontSize: 13, fontWeight: 700, color: C.ledger }}>연결된 보호자 · 1명</p>
          </div>
          <div style={{ display: "flex", alignItems: "center", gap: 14, padding: "16px 18px" }}>
            <div style={{ width: 52, height: 52, borderRadius: "50%", background: "#F0E4D2", display: "flex", alignItems: "center", justifyContent: "center", fontSize: 24, flexShrink: 0 }}>
              👩
            </div>
            <div style={{ flex: 1 }}>
              <p style={{ fontSize: 17, fontWeight: 700, color: C.ink }}>딸 · 김민지</p>
              <div style={{ display: "flex", alignItems: "center", gap: 6, marginTop: 4 }}>
                <div style={{ width: 7, height: 7, borderRadius: "50%", background: SEM.safe.dot }} />
                <p style={{ fontSize: 13, color: C.inkMuted }}>카카오톡으로 알림 받는 중</p>
              </div>
            </div>
            <button style={{ fontSize: 14, color: C.ledger, fontWeight: 600, background: "none", border: "none", cursor: "pointer", fontFamily: "inherit" }}>설정</button>
          </div>
        </div>

        <button style={{ width: "100%", height: 58, borderRadius: 14, background: C.ledgerLight, border: `1.5px dashed ${C.ledgerMid}`, color: C.ledger, fontSize: 17, fontWeight: 700, display: "flex", alignItems: "center", justifyContent: "center", gap: 8, cursor: "pointer", fontFamily: "inherit" }}>
          <Plus size={20} strokeWidth={2.5} />보호자 추가하기
        </button>

        <div style={{ background: C.card, border: `1px solid ${C.line}`, borderRadius: 18, overflow: "hidden" }}>
          <div style={{ padding: "13px 18px", borderBottom: `1px solid ${C.line}` }}>
            <p style={{ fontSize: 15, fontWeight: 700, color: C.ink }}>알림 설정</p>
          </div>
          {[
            { label: "위험 번호 연결 시 즉시 알림", sub: "전화를 받자마자 보호자에게 알려드려요", on: immediate, toggle: () => setImmediate((p) => !p) },
            { label: "매주 확인 요약 보내기", sub: "일주일에 한 번, 카카오톡으로 요약을 보내요", on: weekly, toggle: () => setWeekly((p) => !p) },
          ].map(({ label, sub, on, toggle }, i, arr) => (
            <div key={label} style={{ display: "flex", alignItems: "center", gap: 12, padding: "14px 18px", borderBottom: i < arr.length - 1 ? `1px solid ${C.line}` : "none" }}>
              <div style={{ flex: 1 }}>
                <p style={{ fontSize: 16, fontWeight: 600, color: C.ink }}>{label}</p>
                <p style={{ fontSize: 13, color: C.inkMuted, marginTop: 3 }}>{sub}</p>
              </div>
              <Toggle on={on} onToggle={toggle} />
            </div>
          ))}
        </div>

        <div style={{ background: C.ledgerLight, borderRadius: 14, padding: "14px 18px" }}>
          <p style={{ fontSize: 14, color: C.ledger, lineHeight: 1.65 }}>보호자가 알림을 받으면 같이 상황을 확인하고 도움을 줄 수 있어요.</p>
        </div>
      </div>

      <div style={{ flex: "0 0 8px" }} />
      <NavBar />
    </Screen>
  );
}
