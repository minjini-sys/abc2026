"use client";

import { motion } from "framer-motion";
import { Check } from "lucide-react";
import { cn } from "@/lib/utils";

export function ChipOption({
  label,
  selected,
  onClick,
}: {
  label: string;
  selected: boolean;
  onClick: () => void;
}) {
  return (
    <motion.button
      type="button"
      onClick={onClick}
      whileTap={{ scale: 0.97 }}
      className={cn(
        "flex min-h-14 w-full items-center justify-between rounded-[var(--radius-token-md)] border px-5 py-4 text-left text-[15px] font-medium transition-colors",
        selected
          ? "border-[var(--primary)] bg-[color-mix(in_srgb,var(--primary)_10%,transparent)] text-[var(--foreground)]"
          : "border-[var(--border)] bg-[var(--surface)] text-[var(--foreground)] hover:border-[var(--border-strong)]"
      )}
    >
      {label}
      {selected && <Check className="h-4.5 w-4.5 text-[var(--primary)]" aria-hidden />}
    </motion.button>
  );
}
