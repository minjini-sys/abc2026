"use client";

import { ArrowLeft } from "lucide-react";
import { GlassCard } from "@/components/ui/glass-card";
import { SectionHeading } from "@/components/ui/section-heading";
import { StatusBadge } from "@/components/ui/status-badge";
import { LoadingState } from "@/components/states/loading-state";
import { ErrorState } from "@/components/states/error-state";
import type { TrackingStatus } from "@/lib/types";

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
          <p className="mb-4 text-xs text-[var(--subtle-foreground)]">
            {status.started_at}부터 {status.elapsed_days}일째 · 실제 매수는 하지 않았습니다
          </p>

          <div className="mb-4 flex gap-6">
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

          <div className="flex flex-col gap-2">
            {Object.entries(status.holdings).map(([symbol, h]) => (
              <div key={symbol} className="flex items-center justify-between rounded-[var(--radius-token-sm)] bg-[var(--surface-elevated)] px-3 py-2 text-sm">
                <span className="font-medium text-[var(--foreground)]">{symbol}</span>
                <span className="text-[var(--subtle-foreground)]">
                  {h.weight_pct.toFixed(1)}%{h.shares != null && ` · ${h.shares.toFixed(4)}주`}
                </span>
                <span style={{ color: (h.return_pct ?? 0) >= 0 ? "var(--success)" : "var(--danger)" }} className="font-semibold">
                  {(h.return_pct ?? 0) >= 0 ? "+" : ""}{(h.return_pct ?? 0).toFixed(1)}%
                </span>
              </div>
            ))}
          </div>

          {status.warnings.length > 0 && (
            <p className="mt-3 text-xs text-[var(--danger)]">⚠️ {status.warnings.join("; ")}</p>
          )}
        </GlassCard>
      )}
    </section>
  );
}
