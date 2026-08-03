"use client";

import { useEffect, useRef } from "react";
import { tvSymbol } from "@/lib/tradingview";

/** TradingView 무료 임베드 위젯 (Mini Symbol Overview) — API 키 불필요.
 * innerHTML로 넣은 <script>는 브라우저가 실행하지 않으므로, DOM에 직접 script 엘리먼트를 생성해 붙인다. */
export function TradingViewMiniWidget({ symbol, height = 160 }: { symbol: string; height?: number }) {
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const container = ref.current;
    if (!container) return;
    container.innerHTML = "";

    const widgetDiv = document.createElement("div");
    widgetDiv.className = "tradingview-widget-container__widget";
    container.appendChild(widgetDiv);

    const script = document.createElement("script");
    script.src = "https://s3.tradingview.com/external-embedding/embed-widget-mini-symbol-overview.js";
    script.type = "text/javascript";
    script.async = true;
    script.text = JSON.stringify({
      symbol: tvSymbol(symbol),
      width: "100%",
      height: String(height),
      locale: "kr",
      dateRange: "12M",
      colorTheme: "light",
      isTransparent: true,
      autosize: false,
      largeChartUrl: "",
    });
    container.appendChild(script);
  }, [symbol, height]);

  return <div ref={ref} className="tradingview-widget-container overflow-hidden rounded-[var(--radius-token-md)]" />;
}
