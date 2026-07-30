import { SEM, DISPLAY_FONT, type Sem } from "../lib/tokens";

// The signature element: a hand-stamped verification seal, styled after Korean official-document
// ink stamps (도장) — CallSafe's entire job is stamping a verdict onto something uncertain, so
// this is the one place the design spends real boldness. Rotated a few degrees off-true and built
// from concentric rings + radial notches, the way a real stamp reads as "pressed", not printed.
export function VerdictStamp({ type, size = 148 }: { type: Sem; size?: number }) {
  const s = SEM[type];
  const cx = size / 2;
  const cy = size / 2;
  const outerR = size / 2 - 4;
  const innerR = outerR - 10;
  const notchCount = 20;

  const notches = Array.from({ length: notchCount }, (_, i) => {
    const angle = (i / notchCount) * Math.PI * 2;
    const x1 = cx + Math.cos(angle) * (outerR + 3);
    const y1 = cy + Math.sin(angle) * (outerR + 3);
    const x2 = cx + Math.cos(angle) * (outerR - 2);
    const y2 = cy + Math.sin(angle) * (outerR - 2);
    return <line key={i} x1={x1} y1={y1} x2={x2} y2={y2} stroke={s.dot} strokeWidth={1.4} opacity={0.55} />;
  });

  return (
    <div style={{ transform: "rotate(-6deg)", filter: `drop-shadow(0 3px 0 rgba(0,0,0,0.05))` }}>
      <svg width={size} height={size} viewBox={`0 0 ${size} ${size}`}>
        <circle cx={cx} cy={cy} r={outerR} fill="none" stroke={s.dot} strokeWidth={2.5} />
        <circle cx={cx} cy={cy} r={innerR} fill="none" stroke={s.dot} strokeWidth={1.4} />
        {notches}
        <text
          x={cx}
          y={cy + 2}
          textAnchor="middle"
          dominantBaseline="middle"
          fill={s.dot}
          fontFamily={DISPLAY_FONT}
          fontWeight={700}
          fontSize={size * 0.24}
          letterSpacing={2}
        >
          {s.label}
        </text>
      </svg>
    </div>
  );
}
