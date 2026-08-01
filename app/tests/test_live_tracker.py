"""실시간 추적기 스모크 테스트 — 실데이터 + 실제 FMP 호출 필요."""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core.live_tracker import list_trackings, refresh_tracking, start_tracking
from core.schema import parse_hypotheses

panel = pd.read_parquet(Path(__file__).resolve().parent.parent / "data" / "factors_fmp.parquet")

payload = {
    "hypotheses": [
        {"id": "A", "nickname": "튼튼한 가게 싸게 사기", "fit": "best_match",
         "hypothesis": "", "intuition": "",
         "used_factors": {"priceToBookRatio": -1.0, "returnOnEquity": 2.0, "debtToEquityRatio": -1.0},
         "universe": {"top_n": 25, "top_quantile": 0.3, "n_select": 5}},
    ]
}
hyps, errors = parse_hypotheses(payload)
print("검증 게이트:", f"{len(hyps)}개 통과, 차단: {errors}")
h = hyps[0]

print("\n=== start_tracking ===")
tracking_id = start_tracking(h, monthly_krw=100_000, panel=panel, source="real")
print("tracking_id:", tracking_id)

print("\n=== refresh_tracking (실제 FMP 호출) ===")
status = refresh_tracking(tracking_id)
print("닉네임:", status.nickname)
print("시작일:", status.started_at, "/ 경과일:", status.elapsed_days)
print("납입 가정액:", f"{status.total_contributed:,.0f}원")
print("추정 평가액:", f"{status.estimated_value_krw:,.0f}원")
print("포트폴리오 등락률(근사):", f"{status.portfolio_return_pct:+.2f}%")
print("경고:", status.warnings)
print("보유 종목:")
for sym, hh in status.holdings.items():
    print(f"  {sym}: 비중 {hh['weight_pct']}% / 진입가 {hh['entry_price']:.2f} / 현재가 {hh['current_price']:.2f} / {hh['return_pct']:+.2f}%")

print("\n=== list_trackings ===")
for t in list_trackings():
    print(t)

print("\nOK: 실시간 추적기 스모크 테스트 통과")
