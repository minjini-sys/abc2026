import { cn } from "@/lib/utils";

const TONES = {
  best: "text-[var(--primary)] bg-[color-mix(in_srgb,var(--primary)_14%,transparent)]",
  safer: "text-[var(--success)] bg-[color-mix(in_srgb,var(--success)_14%,transparent)]",
  aggressive: "text-[var(--danger)] bg-[color-mix(in_srgb,var(--danger)_14%,transparent)]",
  neutral: "text-[var(--muted-foreground)] bg-[var(--surface-elevated)]",
} as const;

export function StatusBadge({ tone = "neutral", children }: { tone?: keyof typeof TONES; children: React.ReactNode }) {
  return (
    <span className={cn("inline-block rounded-[var(--radius-token-sm)] px-3 py-1 text-xs font-medium", TONES[tone])}>
      {children}
    </span>
  );
}
