"use client";

import { TIME_RANGES } from "@/lib/timeRanges";

type Props = {
  value: number;
  onChange: (days: number) => void;
};

export default function PeriodSelector({ value, onChange }: Props) {
  return (
    <div className="flex flex-wrap items-center gap-2">
      <span className="text-sm text-textDim">Период:</span>
      {TIME_RANGES.map((item) => {
        const active = value === item.days;
        return (
          <button
            key={item.days}
            onClick={() => onChange(item.days)}
            className={`soft-button rounded-lg px-3 py-1.5 text-sm ${
              active
                ? "bg-accent text-bg"
                : "border border-line bg-panel text-textDim hover:text-textMain"
            }`}
          >
            {item.label}
          </button>
        );
      })}
    </div>
  );
}
