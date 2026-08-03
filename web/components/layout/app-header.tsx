"use client";

import { LogOut } from "lucide-react";
import type { User } from "@/lib/types";

export function AppHeader({
  user,
  onLogout,
  onDashboard,
  onLogin,
}: {
  user: User | null;
  onLogout: () => void;
  onDashboard: () => void;
  onLogin: () => void;
}) {
  return (
    <div className="mx-auto flex max-w-xl items-center justify-end gap-4 px-6 pt-4 text-xs text-[var(--muted-foreground)]">
      {user ? (
        <>
          <button onClick={onDashboard} className="hover:text-[var(--foreground)]">
            내 추적
          </button>
          <span className="hidden truncate sm:inline">{user.email}</span>
          <button onClick={onLogout} className="flex items-center gap-1 hover:text-[var(--danger)]">
            <LogOut className="h-3.5 w-3.5" aria-hidden /> 로그아웃
          </button>
        </>
      ) : (
        <button onClick={onLogin} className="hover:text-[var(--foreground)]">
          로그인
        </button>
      )}
    </div>
  );
}
