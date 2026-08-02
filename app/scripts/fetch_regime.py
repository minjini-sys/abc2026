"""FRED 실업률로 경기 국면(호황/불황)을 분류해 월별 캐시로 저장한다.

강의 Ch2("거시경제 지표 이해와 Regime 분류기 만들기")의 Sahm Rule 로직을 그대로 이식했다:
  실업률 - 최근 12개월 최저 실업률 > 0.5%p 이면 "Recession", 아니면 "Expansion".
12개월 롤링 최솟값은 그 시점까지의 과거 데이터만 쓰므로 미래 정보 누수가 없다
(강의 노트북이 Markov 모델에서 smoothed 대신 filtered 확률을 쓴 것과 같은 이유).
"""
import os
from pathlib import Path

import pandas as pd
import requests

ENV_PATH = Path(__file__).resolve().parent.parent / ".env"
OUT = Path(__file__).resolve().parent.parent / "data"
FRED_URL = "https://api.stlouisfed.org/fred/series/observations"
START = "2000-01-01"  # 12개월 롤링 최솟값 계산을 위해 실제 필요 기간보다 앞서 받음


def load_env():
    for line in ENV_PATH.read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())


def main():
    load_env()
    key = os.environ["FRED_API_KEY"]
    resp = requests.get(FRED_URL, params={
        "series_id": "UNRATE", "api_key": key, "file_type": "json",
        "observation_start": START, "sort_order": "asc",
    }, timeout=30)
    resp.raise_for_status()
    obs = resp.json()["observations"]

    unrate = pd.Series(
        {pd.Timestamp(o["date"]): float(o["value"]) for o in obs if o["value"] != "."}
    ).sort_index()
    unrate.index.name = "date"

    # 월말(ME) 인덱스로 맞춤 (factors_fmp.parquet, usdkrw.parquet과 동일 그리드)
    monthly = unrate.resample("ME").last().ffill()

    # Sahm Rule
    rolling_min_12m = monthly.rolling(12).min()
    sahm_like = (monthly - rolling_min_12m) > 0.5
    regime = sahm_like.map({True: "Recession", False: "Expansion"})

    out_df = pd.DataFrame({"unrate": monthly, "regime": regime}).dropna()

    OUT.mkdir(parents=True, exist_ok=True)
    out_path = OUT / "regime.parquet"
    out_df.to_parquet(out_path)
    print(f"저장 완료: {out_path}")
    print(f"기간: {out_df.index.min().date()} ~ {out_df.index.max().date()} ({len(out_df)}개월)")
    print(f"Recession 개월 수: {(out_df['regime'] == 'Recession').sum()} / {len(out_df)}")
    print(f"최근 12개월:\n{out_df.tail(12)}")


if __name__ == "__main__":
    main()
