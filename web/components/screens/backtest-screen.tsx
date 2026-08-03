"use client";

import { ArrowLeft, RotateCcw } from "lucide-react";
import { DcaChart } from "@/components/ui/dca-chart";
import { GlassCard } from "@/components/ui/glass-card";
import { GradientButton } from "@/components/ui/gradient-button";
import { MetricStat } from "@/components/ui/metric-stat";
import { SectionHeading } from "@/components/ui/section-heading";
import { TradingViewMiniWidget } from "@/components/ui/tradingview-widget";
import { Reveal } from "@/components/motion/reveal";
import type { BacktestResponse, Hypothesis } from "@/lib/types";

export function BacktestScreen({
  hypothesis,
  result,
  monthlyKrw,
  onBack,
  onRestart,
  onTrack,
  canTrack,
}: {
  hypothesis: Hypothesis;
  result: BacktestResponse;
  monthlyKrw: number;
  onBack: () => void;
  onRestart: () => void;
  onTrack: () => void;
  canTrack: boolean;
}) {
  const startYear = result.start_date.slice(0, 4);

  return (
    <section className="mx-auto min-h-[100svh] max-w-xl px-6 py-12">
      <button
        onClick={onBack}
        className="mb-8 inline-flex items-center gap-1.5 text-sm text-[var(--muted-foreground)] hover:text-[var(--foreground)]"
      >
        <ArrowLeft className="h-4 w-4" aria-hidden /> 다른 카드 보기
      </button>

      <SectionHeading
        eyebrow="3단계 · 검증 결과"
        title={hypothesis.nickname}
        gradientWord="이렇게 됐을 거예요"
        subtitle={`매달 ${Math.round(monthlyKrw / 10000)}만원씩, ${startYear}년부터 투자했다면`}
      />

      <div className="mb-2 flex gap-8">
        <MetricStat label="과거 연평균" value={result.cagr * 100} positive={result.cagr >= 0} arrow={result.cagr >= 0 ? "up" : "down"} />
        <MetricStat label="최대 하락" value={result.mdd * 100} positive={false} arrow="down" />
      </div>

      <p className="mb-1 text-xs text-[var(--subtle-foreground)]">
        {result.data_source === "real" ? "실제 시장 데이터 (FMP)" : "연습용 합성 데이터"} · {result.n_symbols}개 종목 · {result.start_date} ~ {result.end_date}
      </p>
      {result.regime_applied && (
        <p className="text-xs text-[var(--subtle-foreground)]">
          📉 경기 침체 국면으로 판단된 {result.recession_months}개월은 주식을 보유하지 않고 쉬어간 것으로 계산했어요.
        </p>
      )}
      {result.data_source === "real" && (
        <p className="mb-4 text-xs text-[var(--subtle-foreground)]">
          {result.fx_applied ? "💱 원/달러 환율을 반영해 원화 환산 수익률로 계산했어요." : "💱 환율 데이터를 찾지 못해 USD 가격을 그대로 사용했어요."}
        </p>
      )}

      <Reveal>
        <GlassCard className="mt-4">
          <DcaChart data={result.dca_curve} />
          <div className="mt-3 flex items-center gap-4 text-xs text-[var(--muted-foreground)]">
            <span className="flex items-center gap-1.5"><span className="h-2 w-2 rounded-full bg-[var(--primary)]" />평가액</span>
            <span className="flex items-center gap-1.5"><span className="h-2 w-2 rounded-full bg-[var(--subtle-foreground)]" />납입 원금</span>
          </div>
        </GlassCard>
      </Reveal>

      <Reveal delay={0.1}>
        <GlassCard className="mt-4">
          <p className="mb-2 font-semibold text-[var(--foreground)]">🤖 AI 선생님의 해석</p>
          <p className="text-[15px] leading-relaxed text-[var(--muted-foreground)]">{result.explanation}</p>
        </GlassCard>
      </Reveal>

      {result.holdings_last.length > 0 && (
        <Reveal delay={0.15}>
          <p className="mt-8 mb-1 font-mono text-xs font-medium tracking-wide text-[var(--muted-foreground)]">
            📈 이 규칙이 지금 고른 종목의 실시간 시세
          </p>
          <p className="mb-4 text-xs text-[var(--subtle-foreground)]">TradingView 무료 위젯 · 매수 추천이 아닌 시세 참고용</p>
          <div className="flex flex-col gap-3">
            {result.holdings_last.slice(0, 5).map((h) => (
              <div key={h.symbol}>
                <p className="mb-1 text-sm font-semibold text-[var(--foreground)]">
                  {h.symbol}{" "}
                  <span className="font-normal text-[var(--subtle-foreground)]">
                    · 비중 {h.weight_pct.toFixed(1)}%
                    {h.shares != null && ` · ${h.shares.toFixed(4)}주`}
                    {h.price_krw != null && ` (주당 약 ${Math.round(h.price_krw).toLocaleString()}원)`}
                  </span>
                </p>
                <TradingViewMiniWidget symbol={h.symbol} />
              </div>
            ))}
          </div>
        </Reveal>
      )}

      <div className="mt-10 flex flex-col gap-3">
        {canTrack && (
          <GradientButton size="lg" onClick={onTrack}>
            이 알고리즘 실시간으로 추적하기 (모의)
          </GradientButton>
        )}
        <GradientButton variant="secondary" onClick={onRestart}>
          <RotateCcw className="h-4 w-4" aria-hidden /> 처음부터
        </GradientButton>
      </div>

      <p className="mt-10 text-xs leading-relaxed text-[var(--subtle-foreground)]">
        ⚠️ 이 내용은 교육 목적의 가설이며 투자 권유가 아닙니다. 백테스트 결과가 좋아도 미래
        수익을 보장하지 않습니다. 미성년자·소액 투자자는 모의투자로 먼저 연습해보세요.
      </p>
    </section>
  );
}
