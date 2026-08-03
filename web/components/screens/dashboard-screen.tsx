"use client";

import { useEffect, useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { TrendingUp, X } from "lucide-react";
import { GlassCard } from "@/components/ui/glass-card";
import { GradientButton } from "@/components/ui/gradient-button";
import { SectionHeading } from "@/components/ui/section-heading";
import { SkeletonCard } from "@/components/states/loading-state";
import { ErrorState } from "@/components/states/error-state";
import { api } from "@/lib/api";
import type { TrackingSummary } from "@/lib/types";

export function DashboardScreen({
  onOpenTracking,
  onStartNew,
}: {
  onOpenTracking: (trackingId: string) => void;
  onStartNew: () => void;
}) {
  const [items, setItems] = useState<TrackingSummary[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [deletingId, setDeletingId] = useState<string | null>(null);
  const [reloadKey, setReloadKey] = useState(0);

  useEffect(() => {
    let cancelled = false;
    api
      .trackingList()
      .then((list) => {
        if (cancelled) return;
        setItems(list);
        setError(null);
      })
      .catch(() => {
        if (!cancelled) setError("추적 목록을 불러오지 못했어요.");
      });
    return () => {
      cancelled = true;
    };
  }, [reloadKey]);

  async function handleDelete(id: string) {
    setDeletingId(id);
    try {
      await api.trackingDelete(id);
      setItems((prev) => (prev ? prev.filter((t) => t.tracking_id !== id) : prev));
    } catch {
      setError("삭제하지 못했어요. 다시 시도해주세요.");
    } finally {
      setDeletingId(null);
    }
  }

  return (
    <section className="mx-auto min-h-[100svh] max-w-xl px-6 py-12">
      <SectionHeading
        eyebrow="내 계정"
        title="모의 추적"
        gradientWord="현황"
        subtitle="시작한 알고리즘들이 지금 어떻게 되고 있는지 한눈에 볼 수 있어요."
      />

      {error && (
        <div className="mb-4">
          <ErrorState message={error} onRetry={() => setReloadKey((k) => k + 1)} />
        </div>
      )}

      {!items && !error && (
        <div className="flex flex-col gap-3" aria-label="추적 목록 불러오는 중" role="status">
          <SkeletonCard />
          <SkeletonCard />
        </div>
      )}

      {items && items.length === 0 && (
        <GlassCard className="text-center">
          <p className="mb-4 text-sm text-[var(--muted-foreground)]">아직 추적 중인 알고리즘이 없어요.</p>
          <GradientButton onClick={onStartNew}>새 알고리즘 만들기</GradientButton>
        </GlassCard>
      )}

      <div className="flex flex-col gap-3">
        <AnimatePresence initial={false}>
          {items?.map((t) => (
            <motion.div
              key={t.tracking_id}
              initial={{ opacity: 1 }}
              exit={{ opacity: 0, height: 0, marginBottom: 0 }}
              transition={{ duration: 0.2 }}
            >
              <GlassCard>
                <div className="flex items-start justify-between gap-3">
                  <button onClick={() => onOpenTracking(t.tracking_id)} className="flex-1 text-left">
                    <p className="font-semibold text-[var(--foreground)]">{t.nickname}</p>
                    <p className="mt-1 flex items-center gap-1 text-xs text-[var(--subtle-foreground)]">
                      <TrendingUp className="h-3.5 w-3.5" aria-hidden /> {t.started_at}부터 {t.elapsed_days}일째
                    </p>
                  </button>
                  <button
                    onClick={() => handleDelete(t.tracking_id)}
                    disabled={deletingId === t.tracking_id}
                    aria-label={`${t.nickname} 추적 삭제`}
                    className="rounded-full p-1.5 text-[var(--subtle-foreground)] transition-colors hover:bg-[var(--surface-elevated)] hover:text-[var(--danger)] disabled:opacity-50"
                  >
                    <X className="h-4 w-4" aria-hidden />
                  </button>
                </div>
              </GlassCard>
            </motion.div>
          ))}
        </AnimatePresence>
      </div>

      {items && items.length > 0 && (
        <div className="mt-6">
          <GradientButton variant="secondary" onClick={onStartNew}>
            새 알고리즘 만들기
          </GradientButton>
        </div>
      )}
    </section>
  );
}
