"use client";

import { useMemo, useState } from "react";
import { ArrowLeft } from "lucide-react";
import { ChipOption } from "@/components/ui/chip-option";
import { GradientButton } from "@/components/ui/gradient-button";
import { StepTransition } from "@/components/motion/page-transition";
import type { InterviewQuestion, Profile } from "@/lib/types";

const FALLBACK_QUESTIONS: InterviewQuestion[] = [
  { key: "monthly_amount_krw", q: "한 달에 얼마 정도 투자할 수 있어요?",
    options: [["5만원", 50000], ["10만원", 100000], ["30만원", 300000], ["50만원 이상", 500000]] },
  { key: "target_annual_return_pct", q: "1년에 몇 % 정도 벌면 만족할 것 같아요?",
    hint: "은행 예금은 약 3%, 미국 주식시장 평균은 약 8~10%예요",
    options: [["은행보다만 (4~5%)", 5], ["시장 평균만큼 (8~10%)", 9], ["공격적으로 (15%+)", 15]] },
  { key: "horizon_years", q: "이 돈을 몇 년 동안 안 빼고 둘 수 있어요?",
    options: [["1년", 1], ["3년", 3], ["5년 이상", 5]] },
  { key: "risk_tolerance", q: "1년 뒤 계좌가 -20%라면 어떻게 할 것 같아요?",
    options: [["다 판다", "low"], ["그냥 둔다", "medium"], ["더 산다", "high"]] },
  { key: "interests", q: "끌리는 쪽은? (복수 선택 가능)",
    options: [["배당 — 월세처럼 따박따박", "dividend"], ["성장 — 미래에 크게", "growth"],
              ["안정 — 잃지 않기", "stability"], ["AI/테크", "tech"]] },
];

type Answers = Record<string, string | number | string[]>;

export function InterviewScreen({
  questions,
  onComplete,
  onBack,
}: {
  questions: InterviewQuestion[] | null;
  onComplete: (profile: Profile) => void;
  onBack: () => void;
}) {
  const qs = questions && questions.length > 0 ? questions : FALLBACK_QUESTIONS;
  const [index, setIndex] = useState(0);
  const [answers, setAnswers] = useState<Answers>({});
  const isMulti = qs[index].key === "interests";
  const current = answers[qs[index].key];

  const canProceed = useMemo(() => {
    if (isMulti) return true; // 복수선택은 0개도 허용
    return current !== undefined;
  }, [current, isMulti]);

  function selectSingle(value: string | number) {
    setAnswers((a) => ({ ...a, [qs[index].key]: value }));
  }

  function toggleMulti(value: string) {
    setAnswers((a) => {
      const arr = (a[qs[index].key] as string[] | undefined) ?? [];
      const next = arr.includes(value) ? arr.filter((v) => v !== value) : [...arr, value];
      return { ...a, [qs[index].key]: next };
    });
  }

  function goNext() {
    if (index < qs.length - 1) {
      setIndex((i) => i + 1);
    } else {
      const monthly = Number(answers["monthly_amount_krw"] ?? 100000);
      onComplete({
        monthly_amount_krw: monthly,
        target_annual_return_pct: Number(answers["target_annual_return_pct"] ?? 5),
        horizon_years: Number(answers["horizon_years"] ?? 3),
        risk_tolerance: (answers["risk_tolerance"] as Profile["risk_tolerance"]) ?? "medium",
        interests: (answers["interests"] as string[]) ?? [],
        is_minor_or_small_account: monthly <= 100000,
      });
    }
  }

  function goPrev() {
    if (index === 0) onBack();
    else setIndex((i) => i - 1);
  }

  return (
    <section className="mx-auto min-h-[100svh] max-w-xl px-6 py-12">
      <button
        onClick={goPrev}
        className="mb-8 inline-flex items-center gap-1.5 text-sm text-[var(--muted-foreground)] hover:text-[var(--foreground)]"
      >
        <ArrowLeft className="h-4 w-4" aria-hidden /> 이전
      </button>

      <div className="mb-8 flex gap-1.5" role="progressbar" aria-valuenow={index + 1} aria-valuemin={1} aria-valuemax={qs.length}>
        {qs.map((_, i) => (
          <div
            key={i}
            className="h-1 flex-1 rounded-full transition-colors"
            style={{ background: i <= index ? "var(--primary)" : "var(--border)" }}
          />
        ))}
      </div>

      <StepTransition stepKey={qs[index].key} direction={1}>
        <p className="mb-1 font-mono text-xs font-medium text-[var(--subtle-foreground)]">
          {index + 1} / {qs.length}
        </p>
        <h2 className="mb-2 text-2xl font-bold text-[var(--foreground)]">{qs[index].q}</h2>
        {qs[index].hint && <p className="mb-6 text-sm text-[var(--muted-foreground)]">{qs[index].hint}</p>}
        {!qs[index].hint && <div className="mb-6" />}

        <div className="flex flex-col gap-3">
          {qs[index].options.map(([label, value]) => {
            const selected = isMulti
              ? ((current as string[]) ?? []).includes(value as string)
              : current === value;
            return (
              <ChipOption
                key={label}
                label={label}
                selected={selected}
                onClick={() => (isMulti ? toggleMulti(value as string) : selectSingle(value))}
              />
            );
          })}
        </div>
      </StepTransition>

      <div className="mt-10">
        <GradientButton size="lg" onClick={goNext} disabled={!canProceed} className="w-full">
          {index < qs.length - 1 ? "다음" : "가설 만들기 →"}
        </GradientButton>
      </div>
    </section>
  );
}
