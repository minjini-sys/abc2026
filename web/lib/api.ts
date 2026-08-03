import type {
  BacktestResponse,
  DataInfo,
  GenerateResponse,
  Hypothesis,
  InterviewQuestion,
  Profile,
  TrackingStatus,
} from "./types";

const BASE = process.env.NEXT_PUBLIC_API_BASE ?? "http://localhost:8000";

async function post<T>(path: string, body: unknown): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!res.ok) throw new Error(`${path} 실패 (${res.status})`);
  return res.json();
}

async function get<T>(path: string): Promise<T> {
  const res = await fetch(`${BASE}${path}`);
  if (!res.ok) throw new Error(`${path} 실패 (${res.status})`);
  return res.json();
}

export const api = {
  questions: () => get<InterviewQuestion[]>("/api/interview/questions"),
  dataInfo: () => get<DataInfo>("/api/data-info"),
  generate: (profile: Profile) => post<GenerateResponse>("/api/interview/generate", profile),
  backtest: (hypothesis: Hypothesis, monthlyKrw: number) =>
    post<BacktestResponse>("/api/backtest/run", { hypothesis, monthly_krw: monthlyKrw }),
  trackingStart: (hypothesis: Hypothesis, monthlyKrw: number) =>
    post<{ tracking_id: string }>("/api/tracking/start", { hypothesis, monthly_krw: monthlyKrw }),
  trackingStatus: (id: string) => get<TrackingStatus>(`/api/tracking/${id}`),
};
