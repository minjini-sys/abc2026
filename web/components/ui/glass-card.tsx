"use client";

import { motion } from "framer-motion";
import type { ReactNode } from "react";
import { cn } from "@/lib/utils";

export function GlassCard({
  children,
  className,
  glow = false,
  interactive = false,
}: {
  children: ReactNode;
  className?: string;
  glow?: boolean;
  interactive?: boolean;
}) {
  const Comp = interactive ? motion.div : "div";
  const hoverProps = interactive
    ? { whileHover: { y: -4, boxShadow: "var(--shadow-lg)" }, transition: { duration: 0.2 } }
    : {};
  return (
    <Comp
      className={cn(
        "rounded-[var(--radius-token-lg)] border border-[var(--border)] bg-[var(--surface)] p-6 shadow-[var(--shadow-md)]",
        glow && "shadow-[var(--shadow-glow)]",
        className
      )}
      {...hoverProps}
    >
      {children}
    </Comp>
  );
}
