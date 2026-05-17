import { ReactNode } from "react";

type Props = {
  label: string;
  value: string;
  icon?: ReactNode;
};

export default function MetricCard({ label, value, icon }: Props) {
  return (
    <div className="soft-card rounded-xl2 border border-line bg-panel p-4 shadow-panel">
      <div className="flex items-center justify-between">
        <p className="text-sm text-textDim">{label}</p>
        {icon ? <span className="text-sm text-textDim">{icon}</span> : null}
      </div>
      <p className="mt-3 text-2xl font-semibold text-textMain">{value}</p>
    </div>
  );
}
