// FMP 무료 티어 실데이터 유니버스(25종목)의 거래소 매핑.
// TradingView 위젯은 "거래소:심볼" 형식이 필요하다 — app/ui/tradingview.py와 동일 매핑.
const EXCHANGE_MAP: Record<string, string> = {
  AAPL: "NASDAQ", MSFT: "NASDAQ", GOOGL: "NASDAQ", AMZN: "NASDAQ",
  META: "NASDAQ", NVDA: "NASDAQ", TSLA: "NASDAQ", PEP: "NASDAQ",
  COST: "NASDAQ", NFLX: "NASDAQ",
  JPM: "NYSE", BAC: "NYSE", WFC: "NYSE", GS: "NYSE", V: "NYSE",
  JNJ: "NYSE", PFE: "NYSE", UNH: "NYSE", ABBV: "NYSE", KO: "NYSE",
  WMT: "NYSE", XOM: "NYSE", CVX: "NYSE", BA: "NYSE", DIS: "NYSE",
};

export function tvSymbol(symbol: string): string {
  return `${EXCHANGE_MAP[symbol] ?? "NASDAQ"}:${symbol}`;
}
