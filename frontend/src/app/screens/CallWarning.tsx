import { useState } from "react";
import { useNavigate } from "react-router";
import { Phone, AlertTriangle, Mic, Loader2 } from "lucide-react";
import { C, SEM } from "../lib/tokens";
import { StatusBar, Btn } from "../components/shared";

export default function CallWarning() {
  const [analyzing, setAnalyzing] = useState(false);
  const navigate = useNavigate();

  function startRecording() {
    setAnalyzing(true);
    // Demo stand-in for: record → upload → STT → RAG/LLM analysis
    setTimeout(() => {
      navigate("/verdict", {
        state: { num: "010-2345-6789", time: "방금", type: "danger", note: "국민건강보험공단 사칭 의심" },
      });
    }, 1400);
  }

  return (
    <div style={{ minHeight: "100vh", display: "flex", flexDirection: "column", background: "linear-gradient(175deg, #0B2336 0%, #0E3A55 100%)", fontFamily: "'Noto Sans KR', sans-serif", position: "relative" }}>
      <StatusBar light />

      <div style={{ display: "flex", flexDirection: "column", alignItems: "center", paddingTop: 36, flex: 1 }}>
        <div style={{ width: 84, height: 84, borderRadius: "50%", background: "rgba(255,255,255,0.09)", border: "1.5px solid rgba(255,255,255,0.13)", display: "flex", alignItems: "center", justifyContent: "center", marginBottom: 16 }}>
          <Phone size={36} color="rgba(255,255,255,0.75)" strokeWidth={1.5} />
        </div>
        <p style={{ fontSize: 14, color: "rgba(255,255,255,0.5)", marginBottom: 6 }}>전화가 오고 있어요</p>
        <p style={{ fontSize: 30, fontWeight: 800, color: "#fff", letterSpacing: "0.04em" }}>010-2345-6789</p>
        <p style={{ fontSize: 14, color: "rgba(255,255,255,0.38)", marginTop: 6 }}>저장되지 않은 번호</p>
      </div>

      <div style={{ background: C.card, borderTopLeftRadius: 28, borderTopRightRadius: 28, padding: "0 24px 28px", boxShadow: "0 -12px 40px rgba(0,0,0,0.35)" }}>
        <div style={{ width: 36, height: 4, background: C.line, borderRadius: 2, margin: "14px auto 18px" }} />

        <div style={{ background: SEM.caution.bg, borderRadius: 16, padding: "16px 18px", display: "flex", gap: 12, marginBottom: 18 }}>
          <AlertTriangle size={24} color={SEM.caution.text} strokeWidth={2.2} style={{ flexShrink: 0, marginTop: 1 }} />
          <div>
            <p style={{ fontSize: 18, fontWeight: 800, color: SEM.caution.text, lineHeight: 1.3 }}>이 번호, 확인이 필요할 수 있어요</p>
            <p style={{ fontSize: 15, color: "#78350F", marginTop: 6, lineHeight: 1.6 }}>보이스피싱으로 신고된 번호예요. 잠깐 확인 후 받는 게 좋을 것 같아요.</p>
          </div>
        </div>

        <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
          {analyzing ? (
            <div style={{ height: 60, borderRadius: 16, background: C.tealLight, display: "flex", alignItems: "center", justifyContent: "center", gap: 10, color: C.teal, fontWeight: 700, fontSize: 16 }}>
              <Loader2 size={20} className="animate-spin" />
              확인하고 있어요…
            </div>
          ) : (
            <Btn label="녹음해서 확인하기" icon={<Mic size={18} strokeWidth={2} />} onClick={startRecording} />
          )}
          <Btn label="그냥 받기" variant="secondary" onClick={() => navigate("/home")} />
        </div>
        <p style={{ textAlign: "center", fontSize: 13, color: C.muted, marginTop: 12 }}>녹음 내용은 분석 후 즉시 삭제돼요</p>
      </div>
    </div>
  );
}
