"use client";

import { useState } from "react";
import { motion } from "framer-motion";
import { ArrowRight } from "lucide-react";
import { GlassCard } from "@/components/ui/glass-card";
import { GradientButton } from "@/components/ui/gradient-button";
import { api } from "@/lib/api";
import { setToken } from "@/lib/auth";
import type { User } from "@/lib/types";

export function AuthScreen({
  onAuthenticated,
  onBack,
}: {
  onAuthenticated: (user: User) => void;
  onBack: () => void;
}) {
  const [mode, setMode] = useState<"login" | "signup">("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      const res = mode === "login" ? await api.login(email, password) : await api.signup(email, password);
      setToken(res.access_token);
      onAuthenticated(res.user);
    } catch {
      setError(
        mode === "login"
          ? "이메일 또는 비밀번호가 올바르지 않아요."
          : "가입에 실패했어요. 이미 있는 이메일이거나 비밀번호가 8자 미만일 수 있어요."
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="mx-auto flex min-h-[100svh] max-w-md flex-col justify-center px-6 py-16">
      <motion.div initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.4 }}>
        <button
          onClick={onBack}
          className="mb-6 text-sm text-[var(--muted-foreground)] hover:text-[var(--foreground)]"
        >
          ← 뒤로
        </button>

        <h1 className="mb-1 font-extrabold tracking-tight text-[var(--foreground)]" style={{ fontSize: "clamp(1.5rem, 6vw, 2rem)" }}>
          {mode === "login" ? "다시 만나서 반가워요" : "계정을 만들어요"}
        </h1>
        <p className="mb-8 text-sm text-[var(--muted-foreground)]">
          모의 추적은 계정에 저장돼서 다음에 또 와서 볼 수 있어요.
        </p>

        <GlassCard>
          <form onSubmit={handleSubmit} className="flex flex-col gap-4" noValidate>
            <div className="flex flex-col gap-1.5">
              <label htmlFor="email" className="text-sm font-medium text-[var(--foreground)]">
                이메일
              </label>
              <input
                id="email"
                type="email"
                autoComplete="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="min-h-11 rounded-[var(--radius-token-sm)] border border-[var(--border-strong)] bg-[var(--surface-elevated)] px-3.5 text-[15px] text-[var(--foreground)] outline-none focus-visible:border-[var(--focus)]"
              />
            </div>

            <div className="flex flex-col gap-1.5">
              <label htmlFor="password" className="text-sm font-medium text-[var(--foreground)]">
                비밀번호
              </label>
              <input
                id="password"
                type="password"
                autoComplete={mode === "login" ? "current-password" : "new-password"}
                required
                minLength={mode === "signup" ? 8 : undefined}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                aria-describedby={error ? "auth-error" : undefined}
                className="min-h-11 rounded-[var(--radius-token-sm)] border border-[var(--border-strong)] bg-[var(--surface-elevated)] px-3.5 text-[15px] text-[var(--foreground)] outline-none focus-visible:border-[var(--focus)]"
              />
              {mode === "signup" && (
                <p className="text-xs text-[var(--subtle-foreground)]">8자 이상으로 만들어주세요.</p>
              )}
            </div>

            {error && (
              <p id="auth-error" role="alert" className="text-sm text-[var(--danger)]">
                {error}
              </p>
            )}

            <GradientButton type="submit" size="lg" disabled={loading} className="mt-2 justify-center">
              {loading ? "처리 중..." : mode === "login" ? "로그인" : "가입하기"} <ArrowRight className="h-4.5 w-4.5" aria-hidden />
            </GradientButton>
          </form>
        </GlassCard>

        <p className="mt-6 text-center text-sm text-[var(--muted-foreground)]">
          {mode === "login" ? "계정이 없으신가요?" : "이미 계정이 있으신가요?"}{" "}
          <button
            onClick={() => {
              setMode(mode === "login" ? "signup" : "login");
              setError(null);
            }}
            className="font-semibold text-[var(--primary)] hover:underline"
          >
            {mode === "login" ? "가입하기" : "로그인"}
          </button>
        </p>
      </motion.div>
    </section>
  );
}
