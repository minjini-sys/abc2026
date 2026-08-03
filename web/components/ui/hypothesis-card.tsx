"use client";

import { ArrowRight, Lightbulb } from "lucide-react";
import { GlassCard } from "@/components/ui/glass-card";
import { StatusBadge } from "@/components/ui/status-badge";
import type { Hypothesis } from "@/lib/types";

const FIT_META: Record<string, { label: string; tone: "best" | "safer" | "aggressive" }> = {
  best_match: { label: "나에게 딱 맞음", tone: "best" },
  safer: { label: "더 안전하게", tone: "safer" },
  aggressive: { label: "공격적 · 참고만", tone: "aggressive" },
};

export function HypothesisCard({
  hypothesis,
  onPick,
}: {
  hypothesis: Hypothesis;
  onPick: () => void;
}) {
  const meta = FIT_META[hypothesis.fit] ?? FIT_META.best_match;
  return (
    <GlassCard interactive glow={hypothesis.fit === "best_match"} className="cursor-pointer" >
      <div onClick={onPick}>
        <StatusBadge tone={meta.tone}>{meta.label}</StatusBadge>
        <h3 className="mt-3 mb-2 text-xl font-bold text-[var(--foreground)]">{hypothesis.nickname}</h3>
        <p className="mb-3 text-[15px] leading-relaxed text-[var(--muted-foreground)]">{hypothesis.hypothesis}</p>
        <p className="mb-4 flex items-start gap-1.5 text-[13px] text-[var(--subtle-foreground)]">
          <Lightbulb className="mt-0.5 h-3.5 w-3.5 shrink-0" aria-hidden />
          {hypothesis.intuition}
        </p>
        <div className="flex flex-wrap gap-2">
          {Object.entries(hypothesis.used_factors).map(([key, weight]) => (
            <span
              key={key}
              className="rounded-[var(--radius-token-sm)] bg-[var(--surface-elevated)] px-3 py-1.5 text-xs font-medium text-[var(--muted-foreground)]"
            >
              {hypothesis.factor_names[key] ?? key}{" "}
              <b className="text-[var(--foreground)]">
                {weight > 0 ? "높게" : "낮게"}
                {Math.abs(weight) !== 1 && ` ×${Math.abs(weight)}`}
              </b>
            </span>
          ))}
        </div>
      </div>
      <button
        onClick={onPick}
        className="mt-5 flex w-full items-center justify-center gap-1.5 rounded-[var(--radius-token-md)] border border-[var(--border-strong)] py-3 text-sm font-semibold text-[var(--foreground)] transition-colors hover:border-[var(--primary)] hover:text-[var(--primary)]"
      >
        이 규칙으로 검증해보기 <ArrowRight className="h-4 w-4" aria-hidden />
      </button>
    </GlassCard>
  );
}
