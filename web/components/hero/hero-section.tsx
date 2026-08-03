"use client";

import { motion } from "framer-motion";
import { ArrowRight, Sparkles } from "lucide-react";
import { GlassCard } from "@/components/ui/glass-card";
import { GradientButton } from "@/components/ui/gradient-button";

export function HeroSection({ onStart }: { onStart: () => void }) {
  return (
    <section className="mx-auto flex min-h-[100svh] max-w-xl flex-col justify-center px-6 py-16">
      <motion.div
        initial={{ opacity: 0, y: 12 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
        className="mb-6 inline-flex w-fit items-center gap-1.5 rounded-full border border-[var(--border-strong)] bg-[var(--surface)] px-3 py-1.5 text-xs font-medium text-[var(--muted-foreground)]"
      >
        <Sparkles className="h-3.5 w-3.5 text-[var(--primary)]" aria-hidden />
        AI 퀀트 메이커
      </motion.div>

      <motion.h1
        initial={{ opacity: 0, y: 16 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.7, delay: 0.1, ease: "easeOut" }}
        className="font-extrabold tracking-tight text-[var(--foreground)]"
        style={{ fontSize: "clamp(2.5rem, 9vw, 4rem)", lineHeight: 1.05, letterSpacing: "-0.03em" }}
      >
        말만 하면
        <br />
        <span className="gradient-text">퀀트 전략</span>이 나와요
      </motion.h1>

      <motion.p
        initial={{ opacity: 0, y: 16 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.7, delay: 0.22, ease: "easeOut" }}
        className="mt-5 max-w-md text-[17px] leading-relaxed text-[var(--muted-foreground)]"
      >
        코딩도, 어려운 용어도 몰라도 괜찮아요. 5개 질문에 답하면 AI가 나만의 투자 규칙을 만들고
        실제 시장 데이터로 검증까지 해드려요.
      </motion.p>

      <motion.div
        initial={{ opacity: 0, y: 16 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.7, delay: 0.34, ease: "easeOut" }}
        className="mt-8"
      >
        <GradientButton size="lg" onClick={onStart}>
          시작하기 <ArrowRight className="h-4.5 w-4.5" aria-hidden />
        </GradientButton>
      </motion.div>

      <motion.div
        initial={{ opacity: 0, y: 24 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.8, delay: 0.5, ease: "easeOut" }}
        className="mt-12"
      >
        <GlassCard className="glass">
          <p className="mb-4 text-xs font-medium text-[var(--muted-foreground)]">인터뷰 완료 · 가설 3개 생성됨</p>
          <div className="flex items-center gap-4">
            <div>
              <p className="text-2xl font-bold text-[var(--success)]">▲ 21.6%</p>
              <p className="text-xs text-[var(--subtle-foreground)]">과거 연평균</p>
            </div>
            <div className="h-8 w-px bg-[var(--border)]" />
            <div>
              <p className="text-2xl font-bold text-[var(--danger)]">▼ -10.1%</p>
              <p className="text-xs text-[var(--subtle-foreground)]">최대 하락</p>
            </div>
          </div>
        </GlassCard>
      </motion.div>

      <p className="mt-10 text-xs leading-relaxed text-[var(--subtle-foreground)]">
        ⚠️ 이 내용은 교육 목적의 가설이며 투자 권유가 아닙니다. 백테스트 결과가 좋아도 미래
        수익을 보장하지 않습니다.
      </p>
    </section>
  );
}
