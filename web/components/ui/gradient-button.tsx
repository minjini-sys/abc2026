"use client";

import { motion } from "framer-motion";
import type { ButtonHTMLAttributes, ReactNode } from "react";
import { cn } from "@/lib/utils";

interface Props extends ButtonHTMLAttributes<HTMLButtonElement> {
  children: ReactNode;
  variant?: "primary" | "secondary";
  size?: "md" | "lg";
}

export function GradientButton({ children, className, variant = "primary", size = "md", ...props }: Props) {
  const base =
    "inline-flex items-center justify-center gap-2 rounded-[var(--radius-token-md)] font-semibold transition-shadow min-h-11 disabled:opacity-50 disabled:pointer-events-none";
  const sizes = { md: "px-6 py-3 text-[15px]", lg: "px-8 py-4 text-[17px]" };
  const variants = {
    primary: "gradient-cta text-[var(--primary-foreground)] shadow-[var(--shadow-glow)]",
    secondary: "bg-[var(--surface)] text-[var(--foreground)] border border-[var(--border-strong)]",
  };
  return (
    <motion.button
      whileHover={{ y: -2 }}
      whileTap={{ y: 0, scale: 0.98 }}
      transition={{ duration: 0.15 }}
      className={cn(base, sizes[size], variants[variant], className)}
      {...(props as any)}
    >
      {children}
    </motion.button>
  );
}
