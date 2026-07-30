import { useState } from "react";
import { useNavigate } from "react-router";
import { ChevronRight } from "lucide-react";
import { C, SEM, DISPLAY_FONT, type Sem } from "../lib/tokens";
import { Screen, StatusBar, NavBar, Chip } from "../components/shared";

type Row = { num: string; time: string; type: Sem; desc: string };

const ROWS: Row[] = [
  { num: "010-9876-5432", time: "어제 오후 3:12", type: "danger", desc: "보이스피싱 신고 다수 접수된 번호" },
  { num: "1588-0082", time: "오늘 오전 9:45", type: "safe", desc: "국민건강보험공단 공식번호" },
  { num: "010-3333-7777", time: "2일 전 오후 1:33", type: "caution", desc: "이 번호는 아직 확인 중이에요" },
  { num: "02-735-6300", time: "3일 전 오전 10:02", type: "safe", desc: "서울시청 공식번호" },
  { num: "010-5555-8888", time: "4일 전 오후 5:40", type: "danger", desc: "금융기관 사칭 신고 32건" },
  { num: "080-999-1234", time: "5일 전 오전 11:15", type: "safe", desc: "고객센터 공식번호 확인됨" },
];

const FILTERS = [
  { k: "all" as const, l: "전체" },
  { k: "danger" as const, l: "위험" },
  { k: "caution" as const, l: "주의" },
  { k: "safe" as const, l: "안전" },
];

export default function History() {
  const [filter, setFilter] = useState<"all" | Sem>("all");
  const navigate = useNavigate();
  const visible = filter === "all" ? ROWS : ROWS.filter((r) => r.type === filter);

  return (
    <Screen>
      <StatusBar />

      <div style={{ padding: "6px 24px 10px" }}>
        <h2 style={{ fontSize: 24, fontWeight: 700, color: C.ink, fontFamily: DISPLAY_FONT }}>확인 기록</h2>
      </div>

      <div style={{ display: "flex", gap: 8, padding: "0 24px 12px" }}>
        {FILTERS.map(({ k, l }) => {
          const on = filter === k;
          return (
            <button
              key={k}
              onClick={() => setFilter(k)}
              style={{
                padding: "7px 16px",
                borderRadius: 100,
                fontSize: 14,
                fontWeight: 700,
                background: on ? C.ledger : C.card,
                color: on ? "#fff" : C.inkMuted,
                border: `1.5px solid ${on ? C.ledger : C.line}`,
                cursor: "pointer",
                fontFamily: "inherit",
                transition: "all 0.15s",
              }}
            >
              {l}
            </button>
          );
        })}
      </div>

      <div style={{ margin: "0 24px", background: C.card, border: `1px solid ${C.line}`, borderRadius: 18, overflow: "hidden" }}>
        {visible.map((r, i) => {
          const s = SEM[r.type];
          return (
            <button
              key={i}
              onClick={() => navigate("/verdict", { state: { ...r, note: r.desc } })}
              style={{ width: "100%", textAlign: "left", display: "flex", alignItems: "center", gap: 12, padding: "14px 18px 14px 0", borderBottom: i < visible.length - 1 ? `1px solid ${C.line}` : "none", borderLeft: `4px solid ${s.bar}`, paddingLeft: 16, background: "none", border: "none", borderBottomStyle: "solid", borderLeftStyle: "solid", cursor: "pointer", fontFamily: "inherit" }}
            >
              <div style={{ flex: 1, minWidth: 0 }}>
                <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 4 }}>
                  <p style={{ fontSize: 17, fontWeight: 700, color: C.ink }}>{r.num}</p>
                  <Chip type={r.type} />
                </div>
                <p style={{ fontSize: 14, color: C.inkMid }}>{r.desc}</p>
                <p style={{ fontSize: 12, color: C.inkMuted, marginTop: 2 }}>{r.time}</p>
              </div>
              <ChevronRight size={17} color={C.lineDark} />
            </button>
          );
        })}
      </div>

      <div style={{ flex: "0 0 8px" }} />
      <NavBar />
    </Screen>
  );
}
