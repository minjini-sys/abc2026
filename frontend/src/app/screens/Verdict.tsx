import { useLocation, useNavigate } from "react-router";
import { X, Users } from "lucide-react";
import { C, SEM, DISPLAY_FONT, type Sem } from "../lib/tokens";
import { Screen, StatusBar, Btn } from "../components/shared";
import { VerdictStamp } from "../components/Stamp";

type VerdictState = { num: string; time?: string; type: Sem; note?: string };

const DEFAULT: VerdictState = { num: "010-2345-6789", type: "danger", note: "국민건강보험공단 사칭 의심" };

const PRESET: Record<Sem, { headline: string; evidence: [string, string][] }> = {
  danger: {
    headline: "위험한 번호예요",
    evidence: [
      ["최근 30일 신고 건수", "48건"],
      ["신고 유형", "기관 사칭"],
    ],
  },
  caution: {
    headline: "아직 확인 중이에요",
    evidence: [
      ["신고 이력", "없음"],
      ["공식기관 목록 일치", "일치하는 곳 없음"],
    ],
  },
  safe: {
    headline: "안전한 번호예요",
    evidence: [
      ["공식기관 목록", "일치함"],
      ["신고 이력", "없음"],
    ],
  },
};

export default function Verdict() {
  const { state } = useLocation();
  const navigate = useNavigate();
  const v = (state as VerdictState) ?? DEFAULT;
  const s = SEM[v.type];
  const p = PRESET[v.type];

  return (
    <Screen>
      <StatusBar />

      <div style={{ display: "flex", alignItems: "center", gap: 10, padding: "6px 20px 10px" }}>
        <button
          onClick={() => navigate("/home")}
          style={{ width: 38, height: 38, borderRadius: "50%", background: C.line, border: "none", cursor: "pointer", display: "flex", alignItems: "center", justifyContent: "center" }}
        >
          <X size={18} color={C.inkMid} strokeWidth={2.5} />
        </button>
        <span style={{ fontSize: 17, fontWeight: 700, color: C.ink }}>확인 결과</span>
      </div>

      <div style={{ padding: "0 24px", display: "flex", flexDirection: "column", gap: 14, flex: 1 }}>
        <div style={{ background: s.bg, borderRadius: 20, padding: "28px 20px", display: "flex", flexDirection: "column", alignItems: "center" }}>
          <div style={{ marginBottom: 14 }}>
            <VerdictStamp type={v.type} />
          </div>
          <p style={{ fontSize: 26, fontWeight: 700, color: s.text, fontFamily: DISPLAY_FONT }}>{p.headline}</p>
          <p style={{ fontSize: 16, color: s.text, marginTop: 6, fontWeight: 600 }}>{v.num}</p>
        </div>

        <div style={{ background: C.card, border: `1px solid ${C.line}`, borderRadius: 18, padding: "18px 20px" }}>
          <p style={{ fontSize: 13, fontWeight: 700, color: C.ledger, marginBottom: 10 }}>콜세이프가 확인한 내용</p>
          <p style={{ fontSize: 17, color: C.ink, lineHeight: 1.65, marginBottom: 12 }}>
            {v.note ?? "이 번호에 대해 확인할 수 있는 정보예요."}
          </p>
          <div style={{ borderTop: `1px solid ${C.line}`, paddingTop: 12, display: "flex", flexDirection: "column", gap: 8 }}>
            {p.evidence.map(([k, val]) => (
              <div key={k} style={{ display: "flex", alignItems: "center", gap: 8 }}>
                <div style={{ width: 8, height: 8, borderRadius: "50%", background: s.dot, flexShrink: 0 }} />
                <p style={{ fontSize: 15, color: C.ink }}>
                  {k}: <strong>{val}</strong>
                </p>
              </div>
            ))}
          </div>
        </div>

        <div style={{ display: "flex", flexDirection: "column", gap: 10, marginTop: "auto", paddingBottom: 24 }}>
          {v.type === "danger" && <Btn label="신고하기" variant="danger" />}
          <Btn label="가족에게 알리기" icon={<Users size={17} strokeWidth={2} />} variant="primary" />
          <Btn label={v.type === "safe" ? "확인했어요" : "괜찮아요, 무시할게요"} variant="secondary" onClick={() => navigate("/home")} />
        </div>
      </div>
    </Screen>
  );
}
