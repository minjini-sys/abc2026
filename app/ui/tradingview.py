"""TradingView 무료 임베드 위젯.

TradingView는 시세 데이터를 API 키 방식으로 팔지 않는다. 대신 누구나 API 키 없이
쓸 수 있는 무료 임베드 위젯(script 삽입, TradingView 브랜딩 포함)을 제공한다
(https://www.tradingview.com/widget/). 여기서는 그 중 "Mini Symbol Overview" 위젯을
써서 추천 종목의 실시간에 가까운(위젯 자체 시세) 미니 차트를 보여준다.

주의: 이건 매수 링크가 아니라 시세 확인용 참고 위젯이다.
"""
import html as html_lib
import json

# 우리 실데이터 유니버스(FMP 무료 티어에서 확보된 25종목)의 거래소 매핑.
# TradingView 위젯은 "거래소:심볼" 형식을 요구한다 — 없으면 심볼만으로 최선 추정하므로
# 정확도를 위해 알고 있는 종목은 명시한다.
_EXCHANGE_MAP = {
    "AAPL": "NASDAQ", "MSFT": "NASDAQ", "GOOGL": "NASDAQ", "AMZN": "NASDAQ",
    "META": "NASDAQ", "NVDA": "NASDAQ", "TSLA": "NASDAQ", "PEP": "NASDAQ",
    "COST": "NASDAQ", "NFLX": "NASDAQ",
    "JPM": "NYSE", "BAC": "NYSE", "WFC": "NYSE", "GS": "NYSE", "V": "NYSE",
    "JNJ": "NYSE", "PFE": "NYSE", "UNH": "NYSE", "ABBV": "NYSE", "KO": "NYSE",
    "WMT": "NYSE", "XOM": "NYSE", "CVX": "NYSE", "BA": "NYSE", "DIS": "NYSE",
}


def tv_symbol(symbol: str) -> str:
    exchange = _EXCHANGE_MAP.get(symbol, "NASDAQ")  # 모르면 대형주 기본값으로 추정
    return f"{exchange}:{symbol}"


def mini_widget_html(symbol: str, height: int = 160) -> str:
    """Mini Symbol Overview 위젯 HTML. Streamlit components.v1.html에 그대로 넣는다."""
    config = {
        "symbol": tv_symbol(symbol),
        "width": "100%",
        "height": str(height),
        "locale": "kr",
        "dateRange": "12M",
        "colorTheme": "light",
        "isTransparent": True,
        "autosize": False,
        "largeChartUrl": "",
    }
    config_json = json.dumps(config, ensure_ascii=False)
    return f"""
<div class="tradingview-widget-container">
  <div class="tradingview-widget-container__widget"></div>
  <script type="text/javascript"
    src="https://s3.tradingview.com/external-embedding/embed-widget-mini-symbol-overview.js"
    async>
  {config_json}
  </script>
</div>
""".strip()
