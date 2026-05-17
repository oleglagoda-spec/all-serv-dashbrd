"use client";

import { ChartDataPoint } from "@/lib/types";
import { formatNumber } from "@/lib/formatters";
import { Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

type Props = {
  data: ChartDataPoint[];
  dataKey?: "followers" | "likes" | "saves";
  title: string;
};

export default function FollowersChart({ data, dataKey = "followers", title }: Props) {
  return (
    <section className="soft-card rounded-xl2 border border-line bg-panel p-5 shadow-panel">
      <h3 className="mb-4 text-base font-semibold text-textMain">{title}</h3>
      <div className="h-72">
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart data={data}>
            <CartesianGrid stroke="#27304a" strokeDasharray="3 3" />
            <XAxis dataKey="date" stroke="#9AA5C3" />
            <YAxis stroke="#9AA5C3" tickFormatter={(value) => formatNumber(value)} />
            <Tooltip
              formatter={(value: number) => formatNumber(value)}
              contentStyle={{ backgroundColor: "#111522", border: "1px solid #27304a", color: "#E8EEFF" }}
            />
            <Area
              type="monotone"
              dataKey={dataKey}
              stroke="#4ac6ff"
              fill="#4ac6ff33"
              strokeWidth={2}
              isAnimationActive={false}
            />
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </section>
  );
}
