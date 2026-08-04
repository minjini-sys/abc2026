export type RiskTolerance = "low" | "medium" | "high";

export interface Profile {
  monthly_amount_krw: number;
  target_annual_return_pct: number;
  horizon_years: number;
  risk_tolerance: RiskTolerance;
  interests: string[];
  is_minor_or_small_account: boolean;
}

export interface Hypothesis {
  id: string;
  nickname: string;
  hypothesis: string;
  intuition: string;
  used_factors: Record<string, number>;
  factor_names: Record<string, string>;
  risk_scenarios: string[];
  counter_argument: string;
  fit: "best_match" | "safer" | "aggressive" | string;
  top_n: number;
  top_quantile: number;
  n_select: number;
}

export interface GenerateResponse {
  markdown: string;
  hypotheses: Hypothesis[];
  warnings: string[];
}

export interface DcaPoint {
  date: string;
  value: number;
  contributed: number;
}

export interface Holding {
  symbol: string;
  weight_pct: number;
  price_krw: number | null;
  shares: number | null;
}

export interface BacktestResponse {
  cagr: number;
  mdd: number;
  sharpe: number;
  ann_vol: number;
  dca_contributed: number;
  dca_final_value: number;
  dca_curve: DcaPoint[];
  holdings_last: Holding[];
  regime_applied: boolean;
  recession_months: number;
  fx_applied: boolean;
  data_source: "real" | "synthetic" | string;
  n_symbols: number;
  start_date: string;
  end_date: string;
  explanation: string;
}

export interface DataInfo {
  source: string;
  n_symbols: number;
  start: string;
  end: string;
}

export interface RemainingHorizonRecommendation {
  remaining_years_used: number;
  horizon_bucket: string;
  used_factors: Record<string, number>;
  factor_names: Record<string, string>;
  reasons: string[];
  backtest_insample: { cagr_pct: number; mdd_pct: number; sharpe: number };
}

export interface TrackingStatus {
  tracking_id: string;
  nickname: string;
  started_at: string;
  elapsed_days: number;
  monthly_krw: number;
  total_contributed: number;
  holdings: Record<string, { weight_pct: number; entry_price: number; current_price?: number; return_pct?: number; shares?: number }>;
  portfolio_return_pct: number;
  estimated_value_krw: number;
  fx_applied: boolean;
  warnings: string[];
  return_curve: { date: string; value: number }[];
  original_horizon_years: number | null;
  remaining_horizon_recommendation: RemainingHorizonRecommendation | null;
}

export interface User {
  id: number;
  email: string;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface TrackingSummary {
  tracking_id: string;
  nickname: string;
  started_at: string;
  elapsed_days: number;
}

export interface InterviewQuestionOption {
  0: string;
  1: string | number;
}

export interface InterviewQuestion {
  key: string;
  q: string;
  hint?: string;
  options: [string, string | number][];
}
