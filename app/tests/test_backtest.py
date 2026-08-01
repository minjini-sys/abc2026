"""엔진 스모크 테스트: 스킬이 생성한 JSON 형식 그대로 넣어 세 성향을 비교."""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core.schema import parse_hypotheses
from core.backtest import run_backtest

panel = pd.read_parquet(Path(__file__).resolve().parent.parent / "data" / "factors_synthetic.parquet")

payload = {
    "hypotheses": [
        {"id": "A", "nickname": "튼튼한 가게 싸게 사기", "fit": "best_match",
         "hypothesis": "", "intuition": "",
         "used_factors": {"priceToBookRatio": -1.0, "returnOnEquity": 2.0, "debtToEquityRatio": -1.0},
         "universe": {"top_n": 300, "top_quantile": 0.1, "n_select": 10}},
        {"id": "B", "nickname": "덜 벌어도 덜 잃기", "fit": "safer",
         "hypothesis": "", "intuition": "",
         "used_factors": {"freeCashFlow": 2.0, "debtToEquityRatio": -2.0, "marketCap": 2.0},
         "universe": {"top_n": 300, "top_quantile": 0.1, "n_select": 5}},
        {"id": "C", "nickname": "성장 모멘텀", "fit": "aggressive",
         "hypothesis": "", "intuition": "",
         "used_factors": {"epsgrowth": 2.0, "netIncomeGrowth": 1.0, "marketCap": -1.0},
         "universe": {"top_n": 300, "top_quantile": 0.1, "n_select": 10}},
        {"id": "X", "nickname": "불량 팩터 테스트", "fit": "best_match",
         "hypothesis": "", "intuition": "",
         "used_factors": {"magicIndicator": 1.0}},
    ]
}

hyps, errors = parse_hypotheses(payload)
print("검증 게이트:", f"{len(hyps)}개 통과, 차단 사유: {errors}")
assert len(hyps) == 3, "불량 팩터 가설이 차단되어야 함"

for h in hyps:
    r = run_backtest(panel, h, monthly_krw=100_000)
    print(f"\n[{h.id}] {h.nickname}")
    print(f"  CAGR {r.cagr:+.1%} | MDD {r.mdd:+.1%} | Sharpe {r.sharpe:.2f} | 변동성 {r.ann_vol:.1%}")
    print(f"  적립식: 납입 {r.dca_contributed:,.0f}원 → 평가 {r.dca_final_value:,.0f}원")
    y2022 = r.monthly_returns["2022"].sum()
    print(f"  2022년 합산 수익률: {y2022:+.1%}")

print("\nOK: 엔진 스모크 테스트 통과")
