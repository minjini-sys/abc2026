import { AnimatedNumber } from "@/components/ui/animated-number";

export function MetricStat({
  label,
  value,
  positive,
  arrow,
}: {
  label: string;
  value: number;
  positive: boolean;
  arrow: "up" | "down";
}) {
  const color = positive ? "var(--success)" : "var(--danger)";
  return (
    <div>
      <p className="flex items-baseline gap-0.5 text-[26px] font-bold" style={{ color }}>
        {arrow === "up" ? "▲" : "▼"}
        <AnimatedNumber value={value} format={(n) => `${n.toFixed(1)}%`} />
      </p>
      <p className="text-xs font-medium text-[var(--subtle-foreground)]">{label}</p>
    </div>
  );
}
