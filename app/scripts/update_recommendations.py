"""IC 분석 결과를 앱이 읽는 추천 파일(app/data/factor_recs.json)로 갱신한다.

실행 시점: 데이터 갱신(fetch_fmp.py) 후, 또는 factor-lab 스킬이 팩터 구성을 바꾼 후.
앱(interview.py)은 이 파일이 있으면 가설 A 생성의 출발점으로 사용한다.
"""
import json
import sys
from datetime import date
from pathlib import Path

import pandas as pd

APP = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(APP))

from core.backtest import run_backtest
from core.factor_lab import (
    add_derived_factors, compute_ic_timeseries, factor_korean_name,
    ic_correlation, suggest_combo, summarize_ic,
)
from core.schema import FACTOR_GLOSSARY, Hypothesis

DATA = APP / "data"
OUT = DATA / "factor_recs.json"


def main():
    panel = add_derived_factors(pd.read_parquet(DATA / "factors_fmp.parquet"))
    n_sym = panel.index.get_level_values("symbol").nunique()
    dates = panel.index.get_level_values("date")

    ic_df = compute_ic_timeseries(panel, list(FACTOR_GLOSSARY))
    stats = summarize_ic(ic_df)
    corr = ic_correlation(ic_df)

    # 앱(app.py)과 동일한 조건으로: 환율(원화 환산) + 경기 국면 반영
    regime_now = None
    regime = None
    rp = DATA / "regime.parquet"
    if rp.exists():
        regime = pd.read_parquet(rp)["regime"]
        regime_now = str(regime.iloc[-1])
    fx = None
    fp = DATA / "usdkrw.parquet"
    if fp.exists():
        fx = pd.read_parquet(fp)["usdkrw"]

    combos = {}
    for risk in ["low", "medium", "high"]:
        sug = suggest_combo(stats, corr, risk_tolerance=risk)
        if not sug.used_factors:
            continue
        hyp = Hypothesis(id="R", nickname=f"IC-{risk}", hypothesis="", intuition="",
                         used_factors=sug.used_factors, risk_scenarios=[],
                         counter_argument="", fit="best_match",
                         top_n=n_sym, top_quantile=0.3, n_select=8)
        r = run_backtest(panel, hyp, monthly_krw=100_000,
                         fx_series=fx, regime_series=regime)
        combos[risk] = {
            "used_factors": sug.used_factors,
            "factor_names": {k: factor_korean_name(k) for k in sug.used_factors},
            "reasons": sug.reasons,
            "backtest_insample": {
                "cagr_pct": round(r.cagr * 100, 1),
                "mdd_pct": round(r.mdd * 100, 1),
                "sharpe": round(r.sharpe, 2),
            },
        }

    payload = {
        "generated_at": date.today().isoformat(),
        "universe": {
            "source": "FMP",
            "n_symbols": int(n_sym),
            "start": str(dates.min().date()),
            "end": str(dates.max().date()),
        },
        "current_regime": regime_now,
        "caveat": ("이 조합은 위 기간의 과거 데이터에서 선택·평가된 인-샘플 결과로, "
                   "미래 성과는 이보다 낮을 가능성이 크다. 소규모 유니버스라 IC는 참고 신호다."),
        "combos": combos,
    }
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"저장: {OUT}")
    print(json.dumps(payload, ensure_ascii=False, indent=2)[:1200])


if __name__ == "__main__":
    main()
