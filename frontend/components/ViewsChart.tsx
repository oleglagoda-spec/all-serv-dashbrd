"use client";

import { ChartDataPoint } from "@/lib/types";
import { formatNumber } from "@/lib/formatters";
import { CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

type Props = {
  data: ChartDataPoint[];
  dataKey?: "views" | "likes" | "saves";
  title: string;
};

export default function ViewsChart({ data, dataKey = "views", title }: Props) {
  return (
    <section className="soft-card rounded-xl2 border border-line bg-panel p-5 shadow-panel">
      <h3 className="mb-4 text-base font-semibold text-textMain">{title}</h3>
      <div className="h-72">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={data}>
            <CartesianGrid stroke="#27304a" strokeDasharray="3 3" />
            <XAxis dataKey="date" stroke="#9AA5C3" />
            <YAxis stroke="#9AA5C3" tickFormatter={(value) => formatNumber(value)} />
            <Tooltip
              formatter={(value: number) => formatNumber(value)}
              contentStyle={{ backgroundColor: "#111522", border: "1px solid #27304a", color: "#E8EEFF" }}
            />
            <Line
              type="monotone"
              dataKey={dataKey}
              stroke="#47D1A8"
              strokeWidth={2.5}
              dot={false}
              isAnimationActive={false}
            />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </section>
  );
}
