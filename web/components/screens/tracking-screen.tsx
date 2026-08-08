"use client";

import { ArrowLeft } from "lucide-react";
import { GlassCard } from "@/components/ui/glass-card";
import { SectionHeading } from "@/components/ui/section-heading";
import { StatusBadge } from "@/components/ui/status-badge";
import { PortfolioDonut } from "@/components/ui/portfolio-donut";
import { DcaChart } from "@/components/ui/dca-chart";
import { TradingViewMiniWidget } from "@/components/ui/tradingview-widget";
import { LoadingState } from "@/components/states/loading-state";
import { ErrorState } from "@/components/states/error-state";
import type { DcaPoint, TrackingStatus } from "@/lib/types";

/** 서버가 주는 return_curve(날짜별 % 등락률)를 "원금 vs 평가액" 선그래프용 데이터로 바꾼다.
 * 백테스트 dca_curve와 같은 근사식(월별 정밀 복리 아님)을 그대로 써서 두 화면의 숫자가
 * 같은 방식으로 계산됐다는 걸 맞춘다 — refresh_tracking()의 elapsed_months 계산과 동일. */
function buildTrackingDcaCurve(status: TrackingStatus): DcaPoint[] {
  const started = new Date(status.started_at).getTime();
  const real = status.return_curve.map((p) => {
    const days = Math.max(0, Math.round((new Date(p.date).getTime() - started) / 86_400_000));
    const months = Math.max(1, Math.floor(days / 30) + 1);
    const contributed = status.monthly_krw * months;
    return { date: p.date, contributed, value: Math.round(contributed * (1 + p.value / 100)) };
  });
  // 시작일 자체는 정의상 등락률 0%(방금 그 가격에 샀으니까)라, 실제 곡선 앞에 이 점을 붙여둔다 —
  // 그래야 추적 1일차처럼 return_curve가 점 하나뿐이어도 "출발점 → 오늘"이 선으로 이어져 보인다.
  const day0 = { date: status.started_at, contributed: status.monthly_krw, value: status.monthly_krw };
  return [day0, ...real];
}

export function TrackingScreen({
  status,
  loading,
  error,
  onBack,
  onRetry,
}: {
  status: TrackingStatus | null;
  loading: boolean;
  error: string | null;
  onBack: () => void;
  onRetry: () => void;
}) {
  const holdingEntries = status ? Object.entries(status.holdings) : [];

  return (
    <section className="mx-auto min-h-[100svh] max-w-xl px-6 py-12">
      <button
        onClick={onBack}
        className="mb-8 inline-flex items-center gap-1.5 text-sm text-[var(--muted-foreground)] hover:text-[var(--foreground)]"
      >
        <ArrowLeft className="h-4 w-4" aria-hidden /> 뒤로
      </button>

      <SectionHeading eyebrow="실시간 추적 (모의)" title="지금까지" gradientWord="이렇게 됐어요" />

      {loading && <LoadingState label="실제 시세를 불러오는 중..." />}
      {error && <ErrorState message={error} onRetry={onRetry} />}

      {status && (
        <GlassCard>
          <StatusBadge tone="best">모의 추적 중</StatusBadge>
          <h3 className="mt-3 text-xl font-bold text-[var(--foreground)]">{status.nickname}</h3>
          <p className="mb-1 text-xs text-[var(--subtle-foreground)]">
            {status.started_at}부터 {status.elapsed_days}일째 · 실제 매수는 하지 않았습니다
          </p>
          <p className="mb-4 text-xs text-[var(--subtle-foreground)]">
            방금 본 백테스트와 <b>같은 규칙</b>을 오늘부터 실제 시세로 계속 검증하는 중이에요.
          </p>

          <div className="mb-6 flex gap-6">
            <div>
              <p
                className="text-2xl font-bold"
                style={{ color: status.portfolio_return_pct >= 0 ? "var(--success)" : "var(--danger)" }}
              >
                {status.portfolio_return_pct >= 0 ? "▲" : "▼"} {status.portfolio_return_pct.toFixed(1)}%
              </p>
              <p className="text-xs text-[var(--subtle-foreground)]">진입 후 등락률(근사)</p>
            </div>
            <div>
              <p className="text-2xl font-bold text-[var(--foreground)]">
                {status.estimated_value_krw.toLocaleString()}원
              </p>
              <p className="text-xs text-[var(--subtle-foreground)]">평가액(근사)</p>
            </div>
          </div>

          {status.return_curve.length > 0 && (
            <div className="mb-6">
              <DcaChart
                data={buildTrackingDcaCurve(status)}
                xTickFormatter={(d) => d.slice(5, 10)}
              />
              <div className="mt-1 flex items-center gap-4 text-xs text-[var(--muted-foreground)]">
                <span className="flex items-center gap-1.5"><span className="h-2 w-2 rounded-full bg-[var(--primary)]" />평가액</span>
                <span className="flex items-center gap-1.5"><span className="h-2 w-2 rounded-full bg-[var(--subtle-foreground)]" />납입 원금</span>
              </div>
            </div>
          )}

          {holdingEntries.length > 0 && (
            <PortfolioDonut
              data={holdingEntries.map(([symbol, h]) => ({
                symbol,
                weightPct: h.weight_pct,
                investedKrw: (status.monthly_krw * h.weight_pct) / 100,
              }))}
              centerLabel="평가액"
              centerValue={`${status.estimated_value_krw.toLocaleString()}원`}
            />
          )}

          <div className="mt-6 flex flex-col gap-2">
            {holdingEntries.map(([symbol, h]) => {
              const investedKrw = Math.round((status.monthly_krw * h.weight_pct) / 100);
              return (
                <div
                  key={symbol}
                  className="flex items-center justify-between rounded-[var(--radius-token-sm)] bg-[var(--surface-elevated)] px-3 py-2 text-sm"
                >
                  <span className="font-medium text-[var(--foreground)]">{symbol}</span>
                  <span className="text-[var(--subtle-foreground)]">
                    {h.weight_pct.toFixed(1)}%{h.shares != null && ` · ${h.shares.toFixed(4)}주`} · {investedKrw.toLocaleString()}원
                  </span>
                  <span style={{ color: (h.return_pct ?? 0) >= 0 ? "var(--success)" : "var(--danger)" }} className="font-semibold">
                    {(h.return_pct ?? 0) >= 0 ? "+" : ""}{(h.return_pct ?? 0).toFixed(1)}%
                  </span>
                </div>
              );
            })}
          </div>

          {status.warnings.length > 0 && (
            <p className="mt-3 text-xs text-[var(--danger)]">⚠️ {status.warnings.join("; ")}</p>
          )}

          {status.remaining_horizon_recommendation && (
            <div className="mt-6 rounded-[var(--radius-token-sm)] bg-[var(--surface-elevated)] p-4">
              <p className="mb-1 text-sm font-semibold text-[var(--foreground)]">
                💡 남은 투자기간(약 {status.remaining_horizon_recommendation.remaining_years_used}년) 기준으로 다시 보면
              </p>
              <p className="mb-2 text-xs text-[var(--subtle-foreground)]">
                지금 보유 중인 종목은 바뀌지 않아요 — 처음 시작할 때 기준으로 고른 그대로예요.
                아래는 "지금부터 남은 기간"만 새로 넣었을 때 데이터가 추천하는 조합 참고용입니다.
              </p>
              <p className="mb-2 text-sm text-[var(--foreground)]">
                {Object.values(status.remaining_horizon_recommendation.factor_names).join(" · ")}
              </p>
              <p className="text-xs text-[var(--subtle-foreground)]">
                과거 데이터 기준 CAGR {status.remaining_horizon_recommendation.backtest_insample.cagr_pct}% ·
                MDD {status.remaining_horizon_recommendation.backtest_insample.mdd_pct}% ·
                샤프 {status.remaining_horizon_recommendation.backtest_insample.sharpe} (인-샘플 참고용)
              </p>
              <p className="mt-2 text-xs text-[var(--subtle-foreground)]">
                이 조합으로 바꾸고 싶다면 "알고리즘 변경"으로 새로 시작해야 반영됩니다.
              </p>
            </div>
          )}

          {holdingEntries.length > 0 && (
            <div className="mt-8">
              <p className="mb-1 font-mono text-xs font-medium tracking-wide text-[var(--muted-foreground)]">
                📈 지금 추적 중인 종목의 실시간 시세
              </p>
              <p className="mb-4 text-xs text-[var(--subtle-foreground)]">TradingView 무료 위젯 · 매수 추천이 아닌 시세 참고용</p>
              <div className="flex flex-col gap-3">
                {holdingEntries.slice(0, 6).map(([symbol]) => (
                  <div key={symbol}>
                    <p className="mb-1 text-sm font-semibold text-[var(--foreground)]">{symbol}</p>
                    <TradingViewMiniWidget symbol={symbol} />
                  </div>
                ))}
              </div>
            </div>
          )}
        </GlassCard>
      )}
    </section>
  );
}
