import { getToken } from "./auth";
import type {
  AuthResponse,
  BacktestResponse,
  DataInfo,
  GenerateResponse,
  Hypothesis,
  InterviewQuestion,
  Profile,
  TrackingStatus,
  TrackingSummary,
  User,
} from "./types";

const BASE = process.env.NEXT_PUBLIC_API_BASE ?? "http://localhost:8000";

function authHeaders(): Record<string, string> {
  const token = getToken();
  return token ? { Authorization: `Bearer ${token}` } : {};
}

async function post<T>(path: string, body: unknown, auth = false): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json", ...(auth ? authHeaders() : {}) },
    body: JSON.stringify(body),
  });
  if (!res.ok) throw new Error(`${path} 실패 (${res.status})`);
  return res.json();
}

async function get<T>(path: string, auth = false): Promise<T> {
  const res = await fetch(`${BASE}${path}`, { headers: auth ? authHeaders() : {} });
  if (!res.ok) throw new Error(`${path} 실패 (${res.status})`);
  return res.json();
}

async function del<T>(path: string): Promise<T> {
  const res = await fetch(`${BASE}${path}`, { method: "DELETE", headers: authHeaders() });
  if (!res.ok) throw new Error(`${path} 실패 (${res.status})`);
  return res.json();
}

export const api = {
  questions: () => get<InterviewQuestion[]>("/api/interview/questions"),
  dataInfo: () => get<DataInfo>("/api/data-info"),
  generate: (profile: Profile) => post<GenerateResponse>("/api/interview/generate", profile),
  backtest: (hypothesis: Hypothesis, monthlyKrw: number) =>
    post<BacktestResponse>("/api/backtest/run", { hypothesis, monthly_krw: monthlyKrw }),

  signup: (email: string, password: string) => post<AuthResponse>("/api/auth/signup", { email, password }),
  login: (email: string, password: string) => post<AuthResponse>("/api/auth/login", { email, password }),
  me: () => get<User>("/api/auth/me", true),

  trackingStart: (hypothesis: Hypothesis, monthlyKrw: number, profile?: Profile) =>
    post<{ tracking_id: string }>("/api/tracking/start", {
      hypothesis, monthly_krw: monthlyKrw,
      horizon_years: profile?.horizon_years ?? null,
      risk_tolerance: profile?.risk_tolerance ?? null,
      target_annual_return_pct: profile?.target_annual_return_pct ?? null,
    }, true),
  trackingStatus: (id: string) => get<TrackingStatus>(`/api/tracking/${id}`, true),
  trackingList: () => get<TrackingSummary[]>("/api/tracking", true),
  trackingDelete: (id: string) => del<{ deleted: string }>(`/api/tracking/${id}`),
};
