export function LoadingState({ label }: { label: string }) {
  return (
    <div className="flex flex-col items-center gap-4 py-16 text-center">
      <div className="h-10 w-10 animate-spin rounded-full border-2 border-[var(--border-strong)] border-t-[var(--primary)]" />
      <p className="text-sm text-[var(--muted-foreground)]">{label}</p>
    </div>
  );
}

export function SkeletonCard() {
  return (
    <div className="animate-pulse rounded-[var(--radius-token-lg)] border border-[var(--border)] bg-[var(--surface)] p-6">
      <div className="mb-3 h-4 w-24 rounded bg-[var(--surface-elevated)]" />
      <div className="mb-2 h-6 w-3/4 rounded bg-[var(--surface-elevated)]" />
      <div className="h-4 w-full rounded bg-[var(--surface-elevated)]" />
    </div>
  );
}
