"""USD/KRW 월말 환율 시계열을 받아온다 (Frankfurter API — 무료, 키 불필요, ECB 공식 환율 기반).

FMP는 forex 히스토리가 유료 플랜 전용이라(402 Premium) 별도 무료 소스를 사용한다.
factors_fmp.parquet의 월말(ME) 날짜 인덱스와 그대로 맞춰 쓸 수 있도록 월말 리샘플까지 해서 저장한다.
"""
from pathlib import Path

import pandas as pd
import requests

OUT = Path(__file__).resolve().parent.parent / "data"
START, END = "2005-01-01", None  # END=None이면 오늘까지 — factors_fmp.parquet가 2006년까지 늘어난 것과 맞춤
BASE_URL = "https://api.frankfurter.app"


def main():
    end = END or pd.Timestamp.today().strftime("%Y-%m-%d")
    resp = requests.get(f"{BASE_URL}/{START}..{end}", params={"from": "USD", "to": "KRW"}, timeout=30)
    resp.raise_for_status()
    rates = resp.json()["rates"]
    if not rates:
        print("받아온 환율이 없습니다.")
        return

    s = pd.Series({pd.Timestamp(d): v["KRW"] for d, v in rates.items()}).sort_index()
    s.index.name = "date"
    monthly = s.resample("ME").last().rename("usdkrw")

    OUT.mkdir(parents=True, exist_ok=True)
    out_path = OUT / "usdkrw.parquet"
    monthly.to_frame().to_parquet(out_path)
    print(f"저장 완료: {out_path}")
    print(f"일별 {len(s)}건 → 월말 리샘플 {len(monthly)}건")
    print(f"기간: {monthly.index.min().date()} ~ {monthly.index.max().date()}")
    print(f"최근 5개월:\n{monthly.tail()}")


if __name__ == "__main__":
    main()
