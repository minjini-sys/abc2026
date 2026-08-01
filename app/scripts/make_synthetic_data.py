"""FMP 키가 없어도 전체 파이프라인이 돌도록 합성 팩터 패널을 생성한다.

퀄리티·가치·성장 팩터가 수익률에 약한 예측력을 갖도록 설계해
(현실 팩터 프리미엄 모사) 백테스트 데모가 그럴듯한 결과를 낸다.
실데이터(FMP)로 교체 시 이 스크립트만 fetch_fmp.py로 대체하면 된다.
"""
from pathlib import Path

import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parent.parent / "data"
N_SYMBOLS = 300
START, END = "2015-01-31", "2025-06-30"
SEED = 42


def main():
    rng = np.random.default_rng(SEED)
    dates = pd.date_range(START, END, freq="ME")
    symbols = [f"STK{i:03d}" for i in range(N_SYMBOLS)]

    # 종목별 고정 특성(퀄리티 성향)과 시가총액 규모
    quality_char = rng.normal(0, 1, N_SYMBOLS)
    log_cap = rng.normal(22, 1.5, N_SYMBOLS)

    rows = []
    prices = np.full(N_SYMBOLS, 100.0)
    for d_i, d in enumerate(dates):
        # 시장 국면: 2020-03 폭락, 2022 약세장 모사
        market = rng.normal(0.008, 0.04)
        if d.strftime("%Y-%m") == "2020-03":
            market = -0.20
        elif d.year == 2022:
            market = rng.normal(-0.02, 0.05)

        quality = quality_char + rng.normal(0, 0.3, N_SYMBOLS)
        value = rng.normal(0, 1, N_SYMBOLS) - 0.2 * quality  # 좋은 회사는 비싸다
        growth = rng.normal(0, 1, N_SYMBOLS)

        # 팩터 프리미엄: 퀄리티·가치·성장이 다음 달 수익률에 약하게 기여
        alpha = 0.005 * quality + 0.003 * value + 0.002 * growth
        beta = 1.0 + 0.25 * growth - 0.30 * quality  # 성장주 고베타, 퀄리티 방어적
        idio = rng.normal(0, 0.06, N_SYMBOLS)
        ret = alpha + beta * market + idio
        prices = prices * (1 + ret)

        cap = np.exp(log_cap) * prices / 100
        df = pd.DataFrame({
            "date": d, "symbol": symbols, "close": prices,
            "marketCap": cap,
            "priceToEarningsRatio": np.exp(2.8 - 0.5 * value + rng.normal(0, 0.2, N_SYMBOLS)),
            "priceToBookRatio": np.exp(0.8 - 0.5 * value + rng.normal(0, 0.2, N_SYMBOLS)),
            "evToEBITDA": np.exp(2.4 - 0.4 * value + rng.normal(0, 0.2, N_SYMBOLS)),
            "returnOnEquity": 0.10 + 0.08 * quality + rng.normal(0, 0.02, N_SYMBOLS),
            "freeCashFlow": cap * (0.04 + 0.02 * quality) / 1e6,
            "debtToEquityRatio": np.exp(0.2 - 0.4 * quality + rng.normal(0, 0.3, N_SYMBOLS)),
            "epsgrowth": 0.05 + 0.10 * growth + rng.normal(0, 0.05, N_SYMBOLS),
            "netIncomeGrowth": 0.05 + 0.09 * growth + rng.normal(0, 0.05, N_SYMBOLS),
            "operatingIncomeGrowth": 0.05 + 0.08 * growth + rng.normal(0, 0.05, N_SYMBOLS),
        })
        rows.append(df)

    panel = pd.concat(rows).set_index(["date", "symbol"]).sort_index()
    OUT.mkdir(parents=True, exist_ok=True)
    panel.to_parquet(OUT / "factors_synthetic.parquet")
    print(f"Saved {OUT / 'factors_synthetic.parquet'}  shape={panel.shape}  "
          f"({dates[0].date()} ~ {dates[-1].date()}, {N_SYMBOLS} symbols)")


if __name__ == "__main__":
    main()
