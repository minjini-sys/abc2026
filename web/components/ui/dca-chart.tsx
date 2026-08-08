"use client";

import { Area, AreaChart, CartesianGrid, Line, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import type { DcaPoint } from "@/lib/types";

export function DcaChart({
  data,
  xTickFormatter,
}: {
  data: DcaPoint[];
  /** 기본은 연도만 표시(장기 백테스트용). 최근 며칠~몇 주짜리 실시간 추적처럼 짧은
   * 구간에서는 연도가 다 똑같아 보이므로 월/일 단위 포맷터를 넘겨서 바꿀 수 있다. */
  xTickFormatter?: (d: string) => string;
}) {
  return (
    <div className="h-[240px] w-full">
      <ResponsiveContainer width="100%" height="100%">
        <AreaChart data={data} margin={{ top: 8, right: 8, left: 0, bottom: 0 }}>
          <defs>
            <linearGradient id="dcaFill" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="var(--primary)" stopOpacity={0.25} />
              <stop offset="100%" stopColor="var(--primary)" stopOpacity={0} />
            </linearGradient>
          </defs>
          <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" vertical={false} />
          <XAxis
            dataKey="date"
            tickFormatter={xTickFormatter ?? ((d: string) => d.slice(0, 4))}
            interval={Math.max(Math.floor(data.length / 5), 1)}
            tick={{ fill: "var(--subtle-foreground)", fontSize: 11 }}
            axisLine={false}
            tickLine={false}
          />
          <YAxis
            tickFormatter={(v: number) => `${Math.round(v / 10000)}만`}
            tick={{ fill: "var(--subtle-foreground)", fontSize: 11 }}
            axisLine={false}
            tickLine={false}
            width={44}
          />
          <Tooltip
            formatter={(value, name) => [
              `${Number(value).toLocaleString()}원`,
              name === "value" ? "평가액" : "납입 원금",
            ]}
            labelFormatter={(d) => String(d)}
            contentStyle={{
              background: "var(--surface-elevated)",
              border: "1px solid var(--border)",
              borderRadius: 12,
              fontSize: 12,
            }}
          />
          <Area type="monotone" dataKey="value" stroke="var(--primary)" strokeWidth={2.5} fill="url(#dcaFill)" name="value" />
          <Line type="monotone" dataKey="contributed" stroke="var(--subtle-foreground)" strokeWidth={1.5} strokeDasharray="4 4" dot={false} name="contributed" />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
}
