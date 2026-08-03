"use client";

import { ArrowLeft } from "lucide-react";
import { HypothesisCard } from "@/components/ui/hypothesis-card";
import { SectionHeading } from "@/components/ui/section-heading";
import { StaggerGroup, StaggerItem } from "@/components/motion/reveal";
import type { Hypothesis, Profile } from "@/lib/types";

export function HypothesisCardsScreen({
  profile,
  hypotheses,
  warnings,
  onPick,
  onBack,
}: {
  profile: Profile;
  hypotheses: Hypothesis[];
  warnings: string[];
  onPick: (h: Hypothesis) => void;
  onBack: () => void;
}) {
  return (
    <section className="mx-auto min-h-[100svh] max-w-xl px-6 py-12">
      <button
        onClick={onBack}
        className="mb-8 inline-flex items-center gap-1.5 text-sm text-[var(--muted-foreground)] hover:text-[var(--foreground)]"
      >
        <ArrowLeft className="h-4 w-4" aria-hidden /> 인터뷰 다시 하기
      </button>

      <SectionHeading
        eyebrow="인터뷰 완료 · 가설 3개 생성됨"
        title="당신을 위한"
        gradientWord="투자 가설 카드"
        subtitle={`월 ${Math.round(profile.monthly_amount_krw / 10000)}만원 · 목표 연 ${profile.target_annual_return_pct}% · ${profile.horizon_years}년`}
      />

      {warnings.map((w, i) => (
        <p key={i} className="mb-3 text-xs text-[var(--subtle-foreground)]">
          ℹ️ {w}
        </p>
      ))}

      <StaggerGroup className="flex flex-col gap-4">
        {hypotheses.map((h) => (
          <StaggerItem key={h.id}>
            <HypothesisCard hypothesis={h} onPick={() => onPick(h)} />
          </StaggerItem>
        ))}
      </StaggerGroup>

      <p className="mt-10 text-xs leading-relaxed text-[var(--subtle-foreground)]">
        ⚠️ 이 내용은 교육 목적의 가설이며 투자 권유가 아닙니다. 백테스트 결과가 좋아도 미래
        수익을 보장하지 않습니다.
      </p>
    </section>
  );
}
