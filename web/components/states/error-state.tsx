import { AlertTriangle } from "lucide-react";
import { GradientButton } from "@/components/ui/gradient-button";

export function ErrorState({ message, onRetry }: { message: string; onRetry?: () => void }) {
  return (
    <div className="flex flex-col items-center gap-4 rounded-[var(--radius-token-lg)] border border-[var(--border)] bg-[var(--surface)] py-12 text-center">
      <AlertTriangle className="h-8 w-8 text-[var(--danger)]" aria-hidden />
      <p className="max-w-xs text-sm text-[var(--muted-foreground)]">{message}</p>
      {onRetry && (
        <GradientButton variant="secondary" onClick={onRetry}>
          다시 시도
        </GradientButton>
      )}
    </div>
  );
}
