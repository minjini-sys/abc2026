import { useNavigate } from "react-router";
import { Shield, Check, ChevronRight, PhoneIncoming } from "lucide-react";
import { C, DISPLAY_FONT, type Sem } from "../lib/tokens";
import { Screen, StatusBar, NavBar, Chip } from "../components/shared";

type Recent = { num: string; time: string; type: Sem; note: string };

const RECENT: Recent[] = [
  { num: "010-9876-5432", time: "어제 오후 3:12", type: "danger", note: "보이스피싱 신고 다수" },
  { num: "1588-0082", time: "오늘 오전 9:45", type: "safe", note: "건강보험공단 공식번호" },
  { num: "010-3333-7777", time: "어제 오전 11:20", type: "caution", note: "확인 진행 중" },
];

const TODAY = new Date().toLocaleDateString("ko-KR", { year: "numeric", month: "long", day: "numeric", weekday: "long" });

export default function Home() {
  const navigate = useNavigate();

  return (
    <Screen>
      <StatusBar />

      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", padding: "6px 24px 14px" }}>
        <div>
          <p style={{ fontSize: 13, color: C.inkMuted }}>{TODAY}</p>
          <h2 style={{ fontSize: 22, fontWeight: 700, color: C.ink, marginTop: 2, fontFamily: DISPLAY_FONT }}>안녕하세요, 박영수 님</h2>
        </div>
        <div style={{ width: 44, height: 44, borderRadius: "50%", background: C.ledgerLight, border: `1.5px solid rgba(31,78,66,0.18)`, display: "flex", alignItems: "center", justifyContent: "center" }}>
          <Shield size={20} color={C.ledger} />
        </div>
      </div>

      <div style={{ margin: "0 24px 14px", borderRadius: 18, background: `linear-gradient(135deg, ${C.ledger} 0%, ${C.ledgerDark} 100%)`, padding: "20px 22px" }}>
        <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 8 }}>
          <div style={{ width: 20, height: 20, borderRadius: "50%", background: "#DDECD1", display: "flex", alignItems: "center", justifyContent: "center" }}>
            <Check size={11} color={C.ledgerDark} strokeWidth={3.5} />
          </div>
          <span style={{ fontSize: 13, color: "rgba(255,255,255,0.7)", fontWeight: 600 }}>보호 중</span>
        </div>
        <p style={{ fontSize: 21, fontWeight: 700, color: "#fff", lineHeight: 1.3, fontFamily: DISPLAY_FONT }}>지금 안전하게 지키고 있어요</p>
        <p style={{ fontSize: 14, color: "rgba(255,255,255,0.6)", marginTop: 5 }}>전화와 문자를 실시간으로 확인하고 있어요</p>
      </div>

      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr 1fr", gap: 8, margin: "0 24px 14px" }}>
        {[
          { val: "47건", sub: "이달 안전 확인" },
          { val: "3건", sub: "이달 위험 차단" },
          { val: "23일", sub: "총 보호 기간" },
        ].map(({ val, sub }) => (
          <div key={sub} style={{ background: C.card, border: `1px solid ${C.line}`, borderRadius: 14, padding: "12px 8px", display: "flex", flexDirection: "column", alignItems: "center" }}>
            <span style={{ fontSize: 22, fontWeight: 800, color: C.ledger, lineHeight: 1 }}>{val}</span>
            <span style={{ fontSize: 11, color: C.inkMuted, textAlign: "center", lineHeight: 1.4, marginTop: 4 }}>{sub}</span>
          </div>
        ))}
      </div>

      <div style={{ margin: "0 24px", background: C.card, border: `1px solid ${C.line}`, borderRadius: 18, overflow: "hidden" }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", padding: "14px 18px 12px", borderBottom: `1px solid ${C.line}` }}>
          <span style={{ fontSize: 15, fontWeight: 700, color: C.ink }}>최근 확인 내역</span>
          <button
            onClick={() => navigate("/history")}
            style={{ display: "flex", alignItems: "center", gap: 2, fontSize: 13, color: C.ledger, fontWeight: 600, background: "none", border: "none", cursor: "pointer", fontFamily: "inherit" }}
          >
            전체 보기<ChevronRight size={14} />
          </button>
        </div>
        {RECENT.map((r, i) => (
          <button
            key={i}
            onClick={() => navigate("/verdict", { state: r })}
            style={{ width: "100%", textAlign: "left", display: "flex", alignItems: "center", gap: 12, padding: "13px 18px", borderBottom: i < RECENT.length - 1 ? `1px solid ${C.line}` : "none", background: "none", border: "none", borderBottomStyle: "solid", cursor: "pointer", fontFamily: "inherit" }}
          >
            <div style={{ flex: 1, minWidth: 0 }}>
              <p style={{ fontSize: 16, fontWeight: 700, color: C.ink }}>{r.num}</p>
              <p style={{ fontSize: 13, color: C.inkMuted, marginTop: 2 }}>{r.time} · {r.note}</p>
            </div>
            <Chip type={r.type} />
          </button>
        ))}
      </div>

      {/* Demo trigger — stands in for a real incoming call until native call detection is wired up */}
      <div style={{ margin: "14px 24px 0" }}>
        <button
          onClick={() => navigate("/call-warning")}
          style={{ width: "100%", display: "flex", alignItems: "center", justifyContent: "center", gap: 8, padding: "12px 16px", borderRadius: 14, background: "none", border: `1.5px dashed ${C.lineDark}`, color: C.inkMuted, fontSize: 14, fontWeight: 600, cursor: "pointer", fontFamily: "inherit" }}
        >
          <PhoneIncoming size={16} />
          데모: 의심 전화 받아보기
        </button>
      </div>

      <div style={{ flex: "0 0 8px" }} />
      <NavBar />
    </Screen>
  );
}
