"use client";

import { Cell, Pie, PieChart, ResponsiveContainer, Tooltip } from "recharts";

const SERIES_COLORS = [
  "var(--chart-series-1)",
  "var(--chart-series-2)",
  "var(--chart-series-3)",
  "var(--chart-series-4)",
  "var(--chart-series-5)",
  "var(--chart-series-6)",
];
const OTHER_COLOR = "var(--subtle-foreground)";
const MAX_SLICES = 6;

export interface DonutSlice {
  symbol: string;
  weightPct: number;
  investedKrw: number;
}

export function PortfolioDonut({
  data,
  centerLabel,
  centerValue,
}: {
  data: DonutSlice[];
  centerLabel: string;
  centerValue: string;
}) {
  const sorted = [...data].sort((a, b) => b.weightPct - a.weightPct);
  const shown = sorted.slice(0, MAX_SLICES);
  const rest = sorted.slice(MAX_SLICES);
  const chartData =
    rest.length > 0
      ? [
          ...shown,
          {
            symbol: "기타",
            weightPct: rest.reduce((s, d) => s + d.weightPct, 0),
            investedKrw: rest.reduce((s, d) => s + d.investedKrw, 0),
          },
        ]
      : shown;

  return (
    <div>
      <div className="relative h-[220px] w-full">
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <defs>
              <filter id="donut-depth" x="-20%" y="-20%" width="140%" height="140%">
                <feDropShadow dx="0" dy="3" stdDeviation="4" floodOpacity="0.25" />
              </filter>
            </defs>
            <Pie
              data={chartData}
              dataKey="weightPct"
              nameKey="symbol"
              innerRadius="62%"
              outerRadius="92%"
              paddingAngle={2}
              stroke="var(--surface)"
              strokeWidth={2}
              filter="url(#donut-depth)"
              isAnimationActive={false}
            >
              {chartData.map((d, i) => (
                <Cell key={d.symbol} fill={d.symbol === "기타" ? OTHER_COLOR : SERIES_COLORS[i % SERIES_COLORS.length]} />
              ))}
            </Pie>
            <Tooltip
              formatter={(value, name) => [`${Number(value).toFixed(1)}%`, String(name)]}
              contentStyle={{
                background: "var(--surface-elevated)",
                border: "1px solid var(--border)",
                borderRadius: 12,
                fontSize: 12,
              }}
            />
          </PieChart>
        </ResponsiveContainer>
        <div className="pointer-events-none absolute inset-0 flex flex-col items-center justify-center">
          <p className="text-lg font-bold text-[var(--foreground)]">{centerValue}</p>
          <p className="text-xs text-[var(--subtle-foreground)]">{centerLabel}</p>
        </div>
      </div>

      <div className="mt-3 flex flex-wrap justify-center gap-x-4 gap-y-1.5">
        {chartData.map((d, i) => (
          <span key={d.symbol} className="flex items-center gap-1.5 text-xs text-[var(--muted-foreground)]">
            <span
              className="h-2 w-2 rounded-full"
              style={{ background: d.symbol === "기타" ? OTHER_COLOR : SERIES_COLORS[i % SERIES_COLORS.length] }}
              aria-hidden
            />
            {d.symbol} {d.weightPct.toFixed(1)}%
          </span>
        ))}
      </div>
    </div>
  );
}
