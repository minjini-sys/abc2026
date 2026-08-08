"use client";

/** 소개 카드 4장에 쓰는 작은 SVG 일러스트. 외부 이미지 없이 각 단계 내용을 직접 표현한다 —
 * 장식이 아니라 그 단계에서 실제로 일어나는 일(질문 응답, 가설 3장, 백테스트 등락, 보유 종목)을
 * 단순화해서 보여준다. 컬러는 전부 디자인 토큰(CSS 변수)이라 다크/라이트 모드에서 자동 대응된다. */

export function InterviewVisual() {
  return (
    <svg viewBox="0 0 220 120" className="h-full w-full" role="img" aria-label="질문에 답하는 인터뷰 화면 미리보기">
      <rect x="10" y="10" width="150" height="26" rx="13" fill="var(--surface-elevated)" stroke="var(--border)" />
      <circle cx="24" cy="23" r="3" fill="var(--muted-foreground)" />
      <rect x="34" y="18" width="110" height="10" rx="5" fill="var(--border-strong)" />
      <rect x="10" y="52" width="62" height="30" rx="15" fill="var(--surface)" stroke="var(--border-strong)" />
      <text x="41" y="71" textAnchor="middle" fontSize="11" fill="var(--muted-foreground)">5만원</text>
      <rect x="78" y="48" width="70" height="38" rx="19" fill="var(--primary)" opacity="0.14" stroke="var(--primary)" strokeWidth="1.5" />
      <text x="113" y="71" textAnchor="middle" fontSize="11" fill="var(--primary)" fontWeight="600">10만원</text>
      <rect x="154" y="52" width="56" height="30" rx="15" fill="var(--surface)" stroke="var(--border-strong)" />
      <text x="182" y="71" textAnchor="middle" fontSize="11" fill="var(--muted-foreground)">30만원</text>
      <rect x="10" y="96" width="90" height="8" rx="4" fill="var(--border)" />
    </svg>
  );
}

export function HypothesisVisual() {
  const cards = [
    { rotate: -8, x: 8, fit: "B", color: "var(--success)" },
    { rotate: 0, x: 0, fit: "A", color: "var(--primary)" },
    { rotate: 8, x: -8, fit: "C", color: "var(--warning)" },
  ];
  return (
    <svg viewBox="0 0 220 120" className="h-full w-full" role="img" aria-label="가설 A, B, C 카드 3장">
      {cards.map((c, i) => (
        <g key={c.fit} transform={`translate(${110 + c.x} 62) rotate(${c.rotate})`}>
          <rect
            x="-52"
            y="-38"
            width="104"
            height="76"
            rx="14"
            fill="var(--surface)"
            stroke={i === 1 ? c.color : "var(--border-strong)"}
            strokeWidth={i === 1 ? 2 : 1}
          />
          <circle cx="-36" cy="-20" r="6" fill={c.color} opacity="0.85" />
          <text x="-36" y="-16.5" textAnchor="middle" fontSize="8" fill="var(--primary-foreground)" fontWeight="700">
            {c.fit}
          </text>
          <rect x="-52" y="0" width="70" height="7" rx="3.5" fill="var(--border)" />
          <rect x="-52" y="14" width="50" height="7" rx="3.5" fill="var(--border)" />
        </g>
      ))}
    </svg>
  );
}

export function BacktestVisual() {
  return (
    <svg viewBox="0 0 220 120" className="h-full w-full" role="img" aria-label="백테스트 수익률 그래프와 등락 표시">
      <polyline
        points="10,88 35,80 60,86 85,58 110,64 135,36 160,44 185,18 210,26"
        fill="none"
        stroke="var(--primary)"
        strokeWidth="3"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      <circle cx="210" cy="26" r="4" fill="var(--primary)" />
      <g transform="translate(24 18)">
        <rect x="-22" y="-13" width="52" height="24" rx="8" fill="var(--success)" opacity="0.14" />
        <path d="M -12 2 L -12 -6 M -12 -6 L -16 -2 M -12 -6 L -8 -2" stroke="var(--success)" strokeWidth="2" fill="none" strokeLinecap="round" strokeLinejoin="round" />
        <text x="2" y="4" fontSize="10" fill="var(--success)" fontWeight="700">21.6%</text>
      </g>
      <g transform="translate(168 96)">
        <rect x="-22" y="-13" width="52" height="24" rx="8" fill="var(--danger)" opacity="0.14" />
        <path d="M -12 -2 L -12 6 M -12 6 L -16 2 M -12 6 L -8 2" stroke="var(--danger)" strokeWidth="2" fill="none" strokeLinecap="round" strokeLinejoin="round" />
        <text x="2" y="4" fontSize="10" fill="var(--danger)" fontWeight="700">10.1%</text>
      </g>
    </svg>
  );
}

export function TrackingVisual() {
  const rows = [
    { sym: "AAPL", pct: "+2.6%", up: true },
    { sym: "JNJ", pct: "-0.5%", up: false },
    { sym: "KO", pct: "+1.1%", up: true },
  ];
  return (
    <svg viewBox="0 0 220 120" className="h-full w-full" role="img" aria-label="실시간 보유 종목과 등락률 목록">
      <circle cx="38" cy="60" r="30" fill="none" stroke="var(--border)" strokeWidth="10" />
      <circle cx="38" cy="60" r="30" fill="none" stroke="var(--primary)" strokeWidth="10" strokeDasharray="141 189" strokeLinecap="round" transform="rotate(-90 38 60)" />
      <circle cx="38" cy="60" r="30" fill="none" stroke="var(--accent)" strokeWidth="10" strokeDasharray="47 189" strokeDashoffset="-141" strokeLinecap="round" transform="rotate(-90 38 60)" />
      {rows.map((r, i) => (
        <g key={r.sym} transform={`translate(84 ${28 + i * 30})`}>
          <rect x="0" y="0" width="126" height="22" rx="8" fill="var(--surface-elevated)" />
          <text x="10" y="15" fontSize="10" fontWeight="700" fill="var(--foreground)">{r.sym}</text>
          <text x="116" y="15" textAnchor="end" fontSize="10" fontWeight="600" fill={r.up ? "var(--success)" : "var(--danger)"}>
            {r.up ? "▲" : "▼"} {r.pct}
          </text>
        </g>
      ))}
    </svg>
  );
}
