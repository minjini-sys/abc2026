"""IC 분석 결과를 앱이 읽는 추천 파일(app/data/factor_recs.json)로 갱신한다.

실행 시점: 데이터 갱신(fetch_fmp.py) 후, 또는 factor-lab 스킬이 팩터 구성을 바꾼 후.
앱(interview.py)은 이 파일이 있으면 가설 A 생성의 출발점으로 사용한다.

투자 기간(horizon)별로 다른 조합을 낸다 — 인터뷰의 1년/3년/5년 선택지에 맞춰 각각
12개월/36개월/60개월 뒤 예측력(IC)을 따로 계산한다. 프리미엄 FMP로 패널이 ~20년까지
늘어나 60개월 horizon도 관측치가 충분하다(이 데이터 기준 180개 안팎). 실제로 기간이
길어질수록 부채비율 같은 퀄리티 팩터와 모멘텀·성장 팩터의 예측력이 뚜렷이 강해지고,
1년 뒤엔 마이너스였던 성장 팩터가 3~5년 뒤엔 플러스로 뒤집히는 패턴이 확인된다.
목표수익률(target_annual_return_pct)도 성향과 별개로 선호 팩터를 더할 수 있게 반영한다
(손실 감내도 기반 회피 목록은 목표수익률로 뒤집지 않는다).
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
    HORIZON_MONTHS_BY_YEARS, add_derived_factors, compute_ic_timeseries,
    factor_korean_name, ic_correlation, suggest_combo, summarize_ic,
)
from core.schema import FACTOR_GLOSSARY, Hypothesis

DATA = APP / "data"
OUT = DATA / "factor_recs.json"

HORIZONS = {f"{y}y": m for y, m in HORIZON_MONTHS_BY_YEARS.items()}  # {"1y":12, "3y":36, "5y":60}
RISK_LEVELS = ["low", "medium", "high"]
RETURN_TARGETS = {"low": 5.0, "medium": 9.0, "high": 15.0}  # 인터뷰 선택지 대표값


def main():
    panel = add_derived_factors(pd.read_parquet(DATA / "factors_fmp.parquet"))
    n_sym = panel.index.get_level_values("symbol").nunique()
    dates = panel.index.get_level_values("date")

    regime_now, regime = None, None
    rp = DATA / "regime.parquet"
    if rp.exists():
        regime = pd.read_parquet(rp)["regime"]
        regime_now = str(regime.iloc[-1])
    fx = None
    fp = DATA / "usdkrw.parquet"
    if fp.exists():
        fx = pd.read_parquet(fp)["usdkrw"]

    def bt(used: dict) -> dict:
        hyp = Hypothesis(id="R", nickname="rec", hypothesis="", intuition="",
                         used_factors=used, risk_scenarios=[], counter_argument="",
                         fit="best_match", top_n=n_sym, top_quantile=0.3, n_select=8)
        r = run_backtest(panel, hyp, monthly_krw=100_000, fx_series=fx, regime_series=regime)
        return {"cagr_pct": round(r.cagr * 100, 1), "mdd_pct": round(r.mdd * 100, 1), "sharpe": round(r.sharpe, 2)}

    combos: dict = {}
    for horizon_name, horizon_months in HORIZONS.items():
        print(f"\n### horizon={horizon_name} ({horizon_months}개월 뒤 예측력 기준) ###")
        ic_df = compute_ic_timeseries(panel, list(FACTOR_GLOSSARY), horizon_months=horizon_months)
        stats = summarize_ic(ic_df)
        corr = ic_correlation(ic_df)
        print(f"  관측치 {len(ic_df)}개월, 유효 팩터 {len(stats)}개")

        combos[horizon_name] = {}
        for risk in RISK_LEVELS:
            combos[horizon_name][risk] = {}
            for return_bucket, target_pct in RETURN_TARGETS.items():
                sug = suggest_combo(stats, corr, risk_tolerance=risk, target_return_pct=target_pct)
                if not sug.used_factors:
                    continue
                combos[horizon_name][risk][return_bucket] = {
                    "used_factors": sug.used_factors,
                    "factor_names": {k: factor_korean_name(k) for k in sug.used_factors},
                    "reasons": sug.reasons,
                    "backtest_insample": bt(sug.used_factors),
                }
                print(f"  [{risk}/{return_bucket}] {sug.used_factors}")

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
                   "미래 성과는 이보다 낮을 가능성이 크다. horizon이 길수록(특히 5y) 겹치는 "
                   "관측치 구간이 늘어나 자기상관에 따른 과신 위험도 함께 커진다는 점을 감안할 것."),
        "horizon_note": ("1y=12개월 뒤, 3y=36개월 뒤, 5y=60개월 뒤 예측력(IC) 기준 — "
                          "인터뷰의 투자기간 선택지(1년/3년/5년 이상)에 그대로 대응한다."),
        "combos": combos,
    }
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n저장: {OUT}")


if __name__ == "__main__":
    main()
