import Link from "next/link";

import { formatNumber } from "@/lib/formatters";

type Props = {
  platform: "youtube" | "tiktok" | "instagram";
  accounts: number;
  followers: number;
  views: number;
  likes: number;
  comments: number;
};

const mapping = {
  youtube: { label: "YouTube", icon: "▶️", href: "/platform/youtube", color: "text-youtube" },
  tiktok: { label: "TikTok", icon: "♪", href: "/platform/tiktok", color: "text-tiktok" },
  instagram: { label: "Instagram", icon: "◎", href: "/platform/instagram", color: "text-instagram" },
};

export default function PlatformSummaryCard({ platform, accounts, followers, views, likes, comments }: Props) {
  const meta = mapping[platform];

  return (
    <Link
      href={meta.href}
      className="soft-card soft-button block rounded-xl2 border border-line bg-panel p-5 shadow-panel hover:border-accent/40"
    >
      <div className="flex items-center justify-between">
        <h3 className={`text-lg font-semibold ${meta.color}`}>
          {meta.icon} {meta.label}
        </h3>
        <span className="text-xs text-textDim">Открыть</span>
      </div>
      <div className="mt-4 grid grid-cols-2 gap-3 text-sm">
        <p className="text-textDim">
          Аккаунты: <span className="text-textMain">{formatNumber(accounts)}</span>
        </p>
        <p className="text-textDim">
          Подписчики: <span className="text-textMain">{formatNumber(followers)}</span>
        </p>
        <p className="text-textDim">
          Просмотры: <span className="text-textMain">{formatNumber(views)}</span>
        </p>
        <p className="text-textDim">
          Лайки: <span className="text-textMain">{formatNumber(likes)}</span>
        </p>
        <p className="text-textDim">
          Комментарии: <span className="text-textMain">{formatNumber(comments)}</span>
        </p>
      </div>
    </Link>
  );
}
