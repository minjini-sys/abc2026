"""팩터 IC 분석 리포트 — factor-lab 스킬이 실행하는 표준 분석 스크립트.

실데이터 패널(factors_fmp.parquet)에 대해:
  1) 화이트리스트 + 가격 파생 팩터 전체의 월별 rank IC 시계열
  2) 팩터별 평균 IC / ICIR / 적중률 요약
  3) IC 상관행렬 (낮은 것끼리 조합해야 분산 효과)
  4) 성향(low/medium/high)별 추천 조합 + 채택/제외 이유
  5) 추천 조합 vs 기존 기본 조합 백테스트 비교 (경기국면·환율 반영 가능 시 반영)

사용법: python app/scripts/analyze_factors.py
"""
import sys
from pathlib import Path

import pandas as pd

APP = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(APP))

from core.backtest import run_backtest
from core.factor_lab import (
    DERIVED_FACTORS, add_derived_factors, compute_ic_timeseries,
    ic_correlation, suggest_combo, summarize_ic,
)
from core.schema import FACTOR_GLOSSARY, Hypothesis

DATA = APP / "data"


def load_optional_series(name: str, col: str) -> pd.Series | None:
    p = DATA / name
    if not p.exists():
        return None
    df = pd.read_parquet(p)
    s = df[col] if col in df.columns else df.iloc[:, 0]
    s.index = pd.to_datetime(df.index if df.index.name else df.iloc[:, 0])
    return s


def main():
    panel = pd.read_parquet(DATA / "factors_fmp.parquet")
    panel = add_derived_factors(panel)
    n_sym = panel.index.get_level_values("symbol").nunique()
    dates = panel.index.get_level_values("date")
    print(f"유니버스: {n_sym}종목 / {dates.min().date()} ~ {dates.max().date()}")
    print("⚠️ 소규모 유니버스 — IC는 참고 신호이며 통계적 확증이 아님\n")

    all_factors = list(FACTOR_GLOSSARY)  # 파생 팩터도 glossary에 포함되어 있음
    ic_df = compute_ic_timeseries(panel, all_factors)
    stats = summarize_ic(ic_df)

    print("=== 1) 팩터별 IC 요약 (ICIR 순) ===")
    print(f"{'팩터':<24}{'평균IC':>8}{'ICIR':>7}{'적중률':>7}{'개월':>5}")
    for st in stats:
        print(f"{st.korean:<22}{st.mean_ic:>+9.3f}{st.icir:>+7.2f}{st.hit_rate:>7.0%}{st.n_months:>5}")

    corr = ic_correlation(ic_df)
    print("\n=== 2) IC 상관행렬 (|0.5| 이상만 표시 — 역할이 겹치는 쌍) ===")
    shown = set()
    for a in corr.columns:
        for b in corr.columns:
            if a < b and abs(corr.loc[a, b]) >= 0.5:
                shown.add((a, b, round(float(corr.loc[a, b]), 2)))
    for a, b, c in sorted(shown, key=lambda x: -abs(x[2])):
        from core.factor_lab import factor_korean_name
        print(f"  {factor_korean_name(a)} ↔ {factor_korean_name(b)}: {c:+.2f}")
    if not shown:
        print("  (0.5 이상 쌍 없음)")

    # 선택적 시리즈 (있으면 백테스트에 반영)
    regime = None
    fx = None
    try:
        rp = DATA / "regime.parquet"
        if rp.exists():
            rdf = pd.read_parquet(rp)
            regime = rdf.iloc[:, 0] if rdf.shape[1] else None
            regime.index = pd.to_datetime(regime.index)
    except Exception as e:
        print(f"(regime 로드 실패: {e})")
    try:
        fp = DATA / "usdkrw.parquet"
        if fp.exists():
            fdf = pd.read_parquet(fp)
            fx = fdf.iloc[:, 0]
            fx.index = pd.to_datetime(fx.index)
    except Exception as e:
        print(f"(fx 로드 실패: {e})")

    def bt(used: dict, name: str):
        hyp = Hypothesis(id="X", nickname=name, hypothesis="", intuition="",
                         used_factors=used, risk_scenarios=[], counter_argument="",
                         fit="best_match", top_n=n_sym, top_quantile=0.3, n_select=8)
        r = run_backtest(panel, hyp, monthly_krw=100_000,
                         fx_series=fx, regime_series=regime)
        print(f"  [{name}] CAGR {r.cagr:+.1%} | MDD {r.mdd:+.1%} | Sharpe {r.sharpe:.2f}"
              + (f" | 침체회피 {r.recession_months}개월" if r.regime_applied else ""))
        return r

    print("\n=== 3) 성향별 추천 조합 ===")
    combos = {}
    for risk in ["low", "medium", "high"]:
        sug = suggest_combo(stats, corr, risk_tolerance=risk)
        combos[risk] = sug
        print(f"\n--- 성향: {risk} ---")
        for reason in sug.reasons:
            print(f"  · {reason}")
        print(f"  → used_factors = {sug.used_factors}")

    print("\n=== 4) 백테스트 비교 (동일 조건: top30%, 8종목, 월간) ===")
    bt({"returnOnEquity": 2.0, "debtToEquityRatio": -2.0, "marketCap": 1.0}, "기존 기본(안전) 조합")
    bt({"priceToBookRatio": -1.0, "returnOnEquity": 2.0, "epsgrowth": 1.0}, "강의 예시 조합")
    for risk, sug in combos.items():
        if sug.used_factors:
            bt(sug.used_factors, f"IC 추천 ({risk})")


if __name__ == "__main__":
    main()
