"use client";

import { useEffect, useRef, useState, useSyncExternalStore } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { ArrowRight, X } from "lucide-react";
import { cn } from "@/lib/utils";
import { BacktestVisual, HypothesisVisual, InterviewVisual, TrackingVisual } from "./intro-visuals";

const STEPS = [
  {
    eyebrow: "1. 인터뷰",
    title: "말만 하면 시작돼요",
    body: "다섯 가지 쉬운 질문에 답하면 끝. 코딩도, 어려운 용어도 몰라도 괜찮아요.",
    Visual: InterviewVisual,
  },
  {
    eyebrow: "2. 가설 생성",
    title: "AI가 가설 3개를 만들어요",
    body: "데이터로 검증된 맞춤 조합 하나와, 더 안전한 대안·더 공격적인 대안까지 함께 보여줘요.",
    Visual: HypothesisVisual,
  },
  {
    eyebrow: "3. 백테스트",
    title: "실제 시장 데이터로 검증",
    body: "20년 넘는 실제 주가로 계산한 수익률과 최대 하락폭을 먼저 확인하고 골라요.",
    Visual: BacktestVisual,
  },
  {
    eyebrow: "4. 실시간 추적",
    title: "마음에 들면, 모의로 추적",
    body: "실제 시세로 지금 얼마가 됐는지, 로그인 후 매일 확인할 수 있어요.",
    Visual: TrackingVisual,
  },
] as const;

const AUTO_ADVANCE_MS = 4200;

// JS가 브라우저에서 실행되기 시작했는지 알려준다. 서버가 만든 HTML에서는 false, 실행된 뒤에는 true.
// 느린 회선에서는 HTML이 먼저 보이고 JS는 몇 초 뒤에 도착하므로, 그동안 버튼을 "준비 중"으로 표시하는 데 쓴다.
const noopSubscribe = () => () => {};
function useHydrated() {
  return useSyncExternalStore(noopSubscribe, () => true, () => false);
}

export function IntroStory({ onFinish }: { onFinish: () => void }) {
  const [index, setIndex] = useState(0);
  const [paused, setPaused] = useState(false);
  const [tilt, setTilt] = useState({ x: 0, y: 0 });
  const cardRef = useRef<HTMLDivElement>(null);
  const hydrated = useHydrated();
  const isLast = index === STEPS.length - 1;

  useEffect(() => {
    if (paused) return;
    const t = setTimeout(() => {
      setIndex((i) => (i === STEPS.length - 1 ? i : i + 1));
    }, AUTO_ADVANCE_MS);
    return () => clearTimeout(t);
  }, [index, paused]);

  function handleMouseMove(e: React.MouseEvent) {
    const rect = cardRef.current?.getBoundingClientRect();
    if (!rect) return;
    const px = (e.clientX - rect.left) / rect.width - 0.5;
    const py = (e.clientY - rect.top) / rect.height - 0.5;
    setTilt({ x: py * -10, y: px * 12 });
  }
  function handleMouseLeave() {
    setTilt({ x: 0, y: 0 });
  }

  const step = STEPS[index];
  const Visual = step.Visual;

  return (
    <section className="relative mx-auto flex min-h-[100svh] max-w-3xl flex-col justify-center px-6 py-16">
      <button
        onClick={onFinish}
        className="absolute right-6 top-6 inline-flex items-center gap-1 text-xs text-[var(--subtle-foreground)] hover:text-[var(--foreground)]"
        aria-label="소개 건너뛰기"
      >
        건너뛰기 <X className="h-3.5 w-3.5" aria-hidden />
      </button>

      {/* 데스크톱: 원근감 있는 카드 스택 + 마우스 반응 틸트. 모바일: 정적 단일 카드(호버 개념이 없어 자동 생략) */}
      <div
        className="mx-auto w-full [perspective:1200px] md:[perspective:1600px]"
        onMouseMove={handleMouseMove}
        onMouseLeave={handleMouseLeave}
      >
        <div className="relative mx-auto h-[380px] w-full max-w-xl sm:h-[420px]">
          {/* 뒤로 살짝 겹쳐 보이는 장식 카드 2장 — 정적, 깊이감만 표현 */}
          <div
            aria-hidden
            className="absolute inset-0 rounded-[var(--radius-token-xl)] border border-[var(--border)] bg-[var(--surface)] opacity-40"
            style={{ transform: "translateZ(-40px) translateY(14px) scale(0.94)" }}
          />
          <div
            aria-hidden
            className="absolute inset-0 rounded-[var(--radius-token-xl)] border border-[var(--border)] bg-[var(--surface)] opacity-70"
            style={{ transform: "translateZ(-20px) translateY(7px) scale(0.97)" }}
          />

          <div
            ref={cardRef}
            className="absolute inset-0 [transform-style:preserve-3d]"
            style={{
              transform: `rotateX(${tilt.x}deg) rotateY(${tilt.y}deg)`,
              transition: "transform 0.25s ease-out",
            }}
          >
            {/* initial={false}: 첫 카드는 등장 애니메이션 없이 서버 HTML에서부터 보이는 상태로 내려간다.
                JS가 늦거나 실패해도 내용이 투명한 채로 남지 않게 하기 위함. 넘기는 카드부터는 애니메이션이 적용된다. */}
            <AnimatePresence mode="wait" initial={false}>
              <motion.div
                key={index}
                initial={{ opacity: 0, rotateY: 28, x: 40 }}
                animate={{ opacity: 1, rotateY: 0, x: 0 }}
                exit={{ opacity: 0, rotateY: -28, x: -40 }}
                transition={{ duration: 0.45, ease: "easeOut" }}
                className="flex h-full flex-col rounded-[var(--radius-token-xl)] border border-[var(--border-strong)] bg-[var(--surface)] p-6 shadow-[var(--shadow-lg)] sm:p-8"
                style={{ transformStyle: "preserve-3d" }}
              >
                <div
                  className="mb-5 flex h-[150px] items-center justify-center rounded-[var(--radius-token-lg)] sm:h-[170px]"
                  style={{ background: "color-mix(in srgb, var(--primary) 6%, var(--surface-elevated))" }}
                >
                  <div className="h-full w-full max-w-[260px] p-4">
                    <Visual />
                  </div>
                </div>
                <p className="mb-1.5 font-mono text-xs font-medium tracking-wide text-[var(--muted-foreground)]">
                  {step.eyebrow}
                </p>
                <h2 className="mb-2 text-xl font-extrabold tracking-tight text-[var(--foreground)] sm:text-2xl">
                  {step.title}
                </h2>
                <p className="max-w-md text-[14px] leading-relaxed text-[var(--muted-foreground)]">{step.body}</p>
              </motion.div>
            </AnimatePresence>
          </div>
        </div>
      </div>

      {/* 진행 점 — 클릭으로 바로 이동 가능, 수동 조작 시 자동 재생 일시정지 */}
      <div className="mt-8 flex items-center justify-center gap-2">
        {STEPS.map((_, i) => (
          <button
            key={i}
            aria-label={`${i + 1}번째 소개로 이동`}
            disabled={!hydrated}
            onClick={() => {
              setIndex(i);
              setPaused(true);
            }}
            className={cn(
              "h-1.5 rounded-full transition-all",
              i === index ? "w-6 bg-[var(--primary)]" : "w-1.5 bg-[var(--border-strong)]"
            )}
          />
        ))}
      </div>

      <div className="mt-8 flex justify-center">
        {isLast ? (
          <button
            onClick={onFinish}
            className="inline-flex items-center gap-2 rounded-[var(--radius-token-md)] px-8 py-4 text-[17px] font-semibold text-[var(--primary-foreground)] gradient-cta"
          >
            시작하기 <ArrowRight className="h-4.5 w-4.5" aria-hidden />
          </button>
        ) : (
          <button
            onClick={() => {
              setIndex((i) => i + 1);
              setPaused(true);
            }}
            disabled={!hydrated}
            aria-busy={!hydrated}
            className="text-sm font-medium text-[var(--muted-foreground)] hover:text-[var(--foreground)] disabled:cursor-wait disabled:opacity-60"
          >
            {hydrated ? "다음" : "불러오는 중…"}
          </button>
        )}
      </div>
    </section>
  );
}
