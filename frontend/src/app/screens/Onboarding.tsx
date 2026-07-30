import { useState } from "react";
import { useNavigate } from "react-router";
import { MessageSquare, Image, PhoneCall, Check, ChevronRight } from "lucide-react";
import { C, DISPLAY_FONT } from "../lib/tokens";
import { Screen, StatusBar, Btn } from "../components/shared";

const STEPS = [
  {
    Icon: MessageSquare,
    title: "문자 메시지를 읽을 수\n있게 해주세요",
    why: "의심스러운 문자가 오면 즉시 확인해서 알려드려요. 문자 내용은 저장하거나 다른 곳으로 보내지 않아요.",
    assurance: "문자 내용은 암호화되어 안전하게 처리되고, 분석 후 즉시 삭제돼요.",
  },
  {
    Icon: Image,
    title: "캡처한 화면을 확인할 수\n있게 해주세요",
    why: "문자나 카카오톡 대화를 캡처해두면, 앱을 따로 열지 않아도 위험한 내용이 있는지 자동으로 확인해드려요.",
    assurance: "새로 캡처된 화면만 확인하고, 예전 사진첩은 들여다보지 않아요.",
  },
  {
    Icon: PhoneCall,
    title: "전화가 오면 바로\n알려드릴게요",
    why: "모르는 번호로 전화가 오면, 받기 전에 위험한 번호인지 먼저 확인해서 알려드려요.",
    assurance: "통화 내용은 녹음에 동의하실 때만 확인하고, 그 외에는 듣지 않아요.",
  },
] as const;

export default function Onboarding() {
  const [step, setStep] = useState(0);
  const navigate = useNavigate();
  const isLast = step === STEPS.length - 1;
  const { Icon, title, why, assurance } = STEPS[step];

  function next() {
    if (isLast) {
      localStorage.setItem("callsafe-onboarded", "1");
      navigate("/home");
    } else {
      setStep((s) => s + 1);
    }
  }

  return (
    <Screen>
      <StatusBar />

      <div style={{ display: "flex", alignItems: "center", gap: 8, padding: "8px 24px 0" }}>
        <div style={{ display: "flex", gap: 5 }}>
          {STEPS.map((_, i) => (
            <div key={i} style={{ height: 5, width: i === step ? 28 : 8, borderRadius: 3, background: i === step ? C.ledger : C.lineDark, transition: "width 0.2s" }} />
          ))}
        </div>
        <span style={{ fontSize: 13, color: C.inkMuted }}>{step + 1} / {STEPS.length}단계</span>
      </div>

      <div style={{ display: "flex", justifyContent: "center", padding: "28px 0 24px" }}>
        <div style={{ width: 108, height: 108, borderRadius: 30, background: C.ledgerLight, display: "flex", alignItems: "center", justifyContent: "center", boxShadow: `0 0 0 14px rgba(31,78,66,0.06)` }}>
          <Icon size={48} color={C.ledger} strokeWidth={1.6} />
        </div>
      </div>

      <div style={{ padding: "0 24px", flex: 1 }}>
        <h1 style={{ fontSize: 26, fontWeight: 700, color: C.ink, lineHeight: 1.35, marginBottom: 18, whiteSpace: "pre-line", fontFamily: DISPLAY_FONT }}>
          {title}
        </h1>

        <div style={{ background: C.card, border: `1px solid ${C.line}`, borderRadius: 18, padding: "18px 20px" }}>
          <p style={{ fontSize: 13, fontWeight: 700, color: C.ledger, marginBottom: 8 }}>왜 필요해요?</p>
          <p style={{ fontSize: 17, color: C.ink, lineHeight: 1.7 }}>{why}</p>
        </div>

        <div style={{ display: "flex", alignItems: "flex-start", gap: 10, marginTop: 14, padding: "0 4px" }}>
          <div style={{ width: 20, height: 20, borderRadius: "50%", background: C.ledger, display: "flex", alignItems: "center", justifyContent: "center", flexShrink: 0, marginTop: 1 }}>
            <Check size={11} color="#fff" strokeWidth={3.5} />
          </div>
          <p style={{ fontSize: 14, color: C.inkMid, lineHeight: 1.6 }}>{assurance}</p>
        </div>
      </div>

      <div style={{ padding: "16px 24px 32px", display: "flex", flexDirection: "column", gap: 10 }}>
        <Btn label={isLast ? "시작하기" : "허용하고 다음으로"} icon={<ChevronRight size={18} strokeWidth={2.5} />} onClick={next} />
        <button
          onClick={next}
          style={{ height: 48, color: C.inkMuted, fontSize: 16, background: "none", border: "none", fontFamily: "inherit", cursor: "pointer" }}
        >
          나중에 할게요
        </button>
      </div>
    </Screen>
  );
}
