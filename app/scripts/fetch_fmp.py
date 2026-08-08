"""FMP 프리미엄 티어로 실데이터 팩터 패널을 만든다.

프리미엄 확인된 확장치 (2026-08-04 테스트, 무료 티어 대비):
  - 일별 주가(historical-price-eod/full): from/to 파라미터가 이제 작동 — AAPL 기준 2006-09부터
    받힌다(종목별로 상장일까지). PRICE_FROM으로 시작일을 지정한다.
  - 연간 재무비율/지표/성장률(ratios, key-metrics, financial-growth): limit을 25까지 올려
    최대 25개 회계연도(종목별 상장·데이터 제공 시작일까지)를 받는다.
  - 일별 시가총액 히스토리는 아직 확인 안 됨 — 기존과 동일하게 연간 key-metrics의 marketCap을
    그 회계연도 구간에 forward-fill해서 근사치로 쓴다(추후 프리미엄 엔드포인트 확인 시 교체).

기간이 훨씬 길어진 만큼(최대 ~20년) factor_lab의 다중 horizon IC(1개월/12개월/36개월/60개월)가
겹치지 않는 관측치를 충분히 확보한다 — 5년 데이터로는 36·60개월 horizon 자체가 불가능했다.

종목당 4콜(price, ratios, key-metrics, financial-growth) × 165종목 ≈ 660콜.
"""
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_fmp import get  # .env 로드 + apikey 부착 GET 헬퍼 재사용

OUT = Path(__file__).resolve().parent.parent / "data"
PRICE_FROM = "2005-01-01"  # 프리미엄으로 from/to가 열려서 최대한 과거까지 요청 (없는 종목은 상장일부터 옴)
FIN_LIMIT = 25  # 연간 재무제표 최대 25개 회계연도

# 유니버스 — 2026-08-05, FMP 프리미엄 company-screener로 생성 후 고정.
# 예전엔 무료 티어라 스크리너를 못 써서 AAPL/MSFT/JPM 같은 유명 대형주 40개를 손으로 골랐는데,
# 이러면 "새 종목 발굴"이라는 앱 목적과 맞지 않게 다 아는 이름만 나온다는 피드백을 받아 교체했다.
# 시가총액 20억~10조 달러(중형~초대형)를 3개 구간으로 나누고, 구간×섹터마다 최대 5개씩
# 무작위로 뽑아 특정 구간/섹터에 쏠리지 않게 했다(전체 스크리닝 결과는 app/scripts/README나
# 커밋 로그에 재현 스크립트 없음 — 필요하면 이 코멘트의 로직을 다시 실행해 재생성 가능).
# 재현성을 위해 매 실행마다 스크리너를 다시 부르지 않고 결과를 여기 고정해 둔다.
UNIVERSE = [
    "AA", "AEP", "AIT", "AM", "AMP", "AMTM", "AMZN", "APD", "ARCB", "ATEX",
    "AU", "AUB", "AXTA", "BA", "BALL", "BCC", "BDC", "BKNG", "BMY", "BROS",
    "BUSE", "BXP", "CAH", "CAR", "CF", "CHD", "CHTR", "CIEN", "CL", "CNP",
    "CNXN", "COCO", "COF", "COHR", "COKE", "COMP", "CTVA", "CVX", "CWT", "DASH",
    "DELL", "DLR", "DPZ", "DTE", "DVA", "EL", "EOG", "EQH", "EQIX", "EQT",
    "ETR", "EXE", "EXPD", "FCPT", "FCX", "FERG", "FLEX", "FOX", "FOXA", "GEV",
    "GILD", "GIS", "GLPI", "GOOGL", "GPOR", "H", "HCC", "HPQ", "HTO", "HUT",
    "HYMC", "IAC", "IDXX", "ILMN", "IQV", "IRON", "ITW", "JKHY", "KDP", "KIM",
    "KMI", "KO", "KRMN", "KTB", "LAMR", "LAUR", "LB", "LITE", "LLY", "LPX",
    "LYV", "MANE", "MAR", "MC", "MCD", "MCK", "MDB", "META", "MIRM", "MLI",
    "MORN", "MS", "MTRN", "MZTI", "NEE", "NEM", "NRG", "NTSK", "O", "OGE",
    "OLLI", "ORA", "OSCR", "PATK", "PCAR", "PEP", "PII", "PLD", "PNC", "POR",
    "QLYS", "QS", "QTWO", "RDDT", "RITM", "RKLB", "RKT", "RLAY", "RPM", "RS",
    "SBAC", "SBRA", "SCCO", "SKY", "SNAP", "SNDK", "SPHR", "SRE", "STT", "SUNC",
    "TALO", "TFC", "TGT", "TMUS", "TRMB", "TSCO", "TSLA", "TTC", "UE", "UNFI",
    "UNIT", "UPS", "VG", "VNOM", "VSNT", "WBD", "WELL", "WM", "WMB", "WMT",
    "WST", "WTRG", "XEL", "XOM", "ZION",
]

RATIO_FIELDS = {
    "priceToEarningsRatio": "priceToEarningsRatio",
    "priceToBookRatio": "priceToBookRatio",
    "debtToEquityRatio": "debtToEquityRatio",
    "dividendYield": "dividendYield",
}
KEY_METRIC_FIELDS = {
    "evToEBITDA": "evToEBITDA",
    "returnOnEquity": "returnOnEquity",
    "freeCashFlow": "freeCashFlowYield",  # 절대값 대신 정규화된 수익률 사용 (섹터 간 비교 가능)
    "marketCap": "marketCap",
}
GROWTH_FIELDS = {
    "epsgrowth": "epsgrowth",
    "netIncomeGrowth": "netIncomeGrowth",
    "operatingIncomeGrowth": "operatingIncomeGrowth",
}


def fetch_symbol(symbol: str) -> pd.DataFrame | None:
    """월별 (date, symbol) 인덱스의 팩터 패널 조각을 반환. 실패 시 None."""
    _, _, price_r = get("historical-price-eod/full", symbol=symbol,
                        **{"from": PRICE_FROM, "to": pd.Timestamp.today().strftime("%Y-%m-%d")})
    if price_r.status_code != 200:
        print(f"  [{symbol}] price 실패: {price_r.status_code}")
        return None
    price = pd.DataFrame(price_r.json())
    if price.empty:
        return None
    price["date"] = pd.to_datetime(price["date"])
    price = price.sort_values("date").set_index("date")
    monthly_close = price["close"].resample("ME").last().dropna()
    if len(monthly_close) < 13:
        print(f"  [{symbol}] 데이터 부족 ({len(monthly_close)}개월)")
        return None

    annual = pd.DataFrame(index=monthly_close.index)
    for label, (path, fields) in {
        "ratios": ("ratios", RATIO_FIELDS),
        "key-metrics": ("key-metrics", KEY_METRIC_FIELDS),
        "financial-growth": ("financial-growth", GROWTH_FIELDS),
    }.items():
        _, _, r = get(path, symbol=symbol, period="annual", limit=FIN_LIMIT)
        if r.status_code != 200:
            print(f"  [{symbol}] {label} 실패: {r.status_code}")
            continue
        rows = pd.DataFrame(r.json())
        if rows.empty:
            continue
        rows["date"] = pd.to_datetime(rows["date"])
        rows = rows.sort_values("date").set_index("date")
        for our_key, fmp_key in fields.items():
            if fmp_key not in rows.columns:
                continue
            # 회계연도 발표일 시점 값을 월별 인덱스에 맞춰 forward-fill (그 다음 발표 전까지 유효)
            series = rows[fmp_key].reindex(
                rows.index.union(monthly_close.index)
            ).sort_index().ffill()
            annual[our_key] = series.reindex(monthly_close.index, method="ffill")

    out = annual.copy()
    out["close"] = monthly_close
    out["symbol"] = symbol
    out = out.dropna(subset=[c for c in out.columns if c not in ("symbol",)], how="any")
    return out.reset_index().rename(columns={"index": "date"})


def main():
    parts = []
    for i, sym in enumerate(UNIVERSE, 1):
        print(f"[{i}/{len(UNIVERSE)}] {sym} ...")
        df = fetch_symbol(sym)
        if df is not None and not df.empty:
            parts.append(df)
        time.sleep(0.15)  # 레이트리밋 여유

    if not parts:
        print("수집된 데이터가 없습니다.")
        return

    panel = pd.concat(parts).set_index(["date", "symbol"]).sort_index()
    OUT.mkdir(parents=True, exist_ok=True)
    out_path = OUT / "factors_fmp.parquet"
    panel.to_parquet(out_path)
    n_symbols = panel.index.get_level_values("symbol").nunique()
    dates = panel.index.get_level_values("date")
    print(f"\n저장 완료: {out_path}")
    print(f"종목 {n_symbols}개 / {dates.min().date()} ~ {dates.max().date()} / shape={panel.shape}")


if __name__ == "__main__":
    main()
