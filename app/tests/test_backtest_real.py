"""실데이터(FMP 무료 티어, 25종목) 스모크 테스트."""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core.schema import parse_hypotheses
from core.backtest import run_backtest

panel = pd.read_parquet(Path(__file__).resolve().parent.parent / "data" / "factors_fmp.parquet")
print("종목 수:", panel.index.get_level_values("symbol").nunique())
print("기간:", panel.index.get_level_values("date").min(), "~", panel.index.get_level_values("date").max())
print("결측치 비율:\n", panel.isna().mean().round(2))

payload = {
    "hypotheses": [
        {"id": "A", "nickname": "튼튼한 가게 싸게 사기", "fit": "best_match",
         "hypothesis": "", "intuition": "",
         "used_factors": {"priceToBookRatio": -1.0, "returnOnEquity": 2.0, "debtToEquityRatio": -1.0},
         "universe": {"top_n": 25, "top_quantile": 0.3, "n_select": 8}},
        {"id": "C", "nickname": "성장 모멘텀", "fit": "aggressive",
         "hypothesis": "", "intuition": "",
         "used_factors": {"epsgrowth": 2.0, "netIncomeGrowth": 1.0, "marketCap": -1.0},
         "universe": {"top_n": 25, "top_quantile": 0.3, "n_select": 8}},
    ]
}
hyps, errors = parse_hypotheses(payload)
print("\n검증 게이트:", f"{len(hyps)}개 통과, 차단: {errors}")

for h in hyps:
    r = run_backtest(panel, h, monthly_krw=100_000)
    print(f"\n[{h.id}] {h.nickname}")
    print(f"  CAGR {r.cagr:+.1%} | MDD {r.mdd:+.1%} | Sharpe {r.sharpe:.2f} | 변동성 {r.ann_vol:.1%}")
    print(f"  적립식: 납입 {r.dca_contributed:,.0f}원 -> 평가 {r.dca_final_value:,.0f}원")
    y2022 = r.monthly_returns[r.monthly_returns.index.year == 2022].sum()
    print(f"  2022년 합산 수익률: {y2022:+.1%}")
    print(f"  최근 보유: {list(r.holdings_last.index[:5])}")
