"use client";

import { deleteAccount } from "@/lib/api";
import { formatDate, formatNumber, formatPlatformName } from "@/lib/formatters";
import { SocialAccount } from "@/lib/types";
import { useState } from "react";

type Props = {
  account: SocialAccount;
  onDeleted: () => Promise<void> | void;
};

const icons = {
  youtube: "▶️",
  tiktok: "♪",
  instagram: "◎",
};

export default function AccountCard({ account, onDeleted }: Props) {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const metrics = account.latest_snapshot;

  async function handleDelete() {
    try {
      setLoading(true);
      setError(null);
      await deleteAccount(account.id);
      await onDeleted();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Не удалось удалить");
    } finally {
      setLoading(false);
    }
  }

  return (
    <article className="soft-card rounded-xl2 border border-line bg-panel p-5 shadow-panel">
      <div className="flex items-start justify-between gap-3">
        <div>
          <p className="text-sm text-textDim">
            {icons[account.platform]} {formatPlatformName(account.platform)}
          </p>
          <h3 className="text-lg font-semibold text-textMain">{account.display_name}</h3>
          <p className="text-sm text-textDim">@{account.username}</p>
          <a
            href={account.profile_url}
            target="_blank"
            rel="noreferrer"
            className="mt-1 block text-sm text-accent hover:underline"
          >
            {account.profile_url}
          </a>
        </div>
        <button
          onClick={handleDelete}
          disabled={loading}
          className="soft-button rounded-lg border border-red-400/40 px-3 py-1 text-xs font-semibold text-red-300 hover:bg-red-500/10 disabled:opacity-60"
        >
          {loading ? "Удаление..." : "Удалить"}
        </button>
      </div>

      <div className="mt-4 grid grid-cols-2 gap-3 text-sm md:grid-cols-4">
        <p className="text-textDim">
          Подписчики: <span className="text-textMain">{formatNumber(metrics?.followers_count ?? 0)}</span>
        </p>
        <p className="text-textDim">
          Просмотры: <span className="text-textMain">{formatNumber(metrics?.total_views ?? 0)}</span>
        </p>
        <p className="text-textDim">
          Лайки: <span className="text-textMain">{formatNumber(metrics?.total_likes ?? 0)}</span>
        </p>
        <p className="text-textDim">
          Комментарии: <span className="text-textMain">{formatNumber(metrics?.total_comments ?? 0)}</span>
        </p>
        <p className="text-textDim">
          Репосты: <span className="text-textMain">{formatNumber(metrics?.total_shares ?? 0)}</span>
        </p>
        <p className="text-textDim">
          Сохранения: <span className="text-textMain">{formatNumber(metrics?.total_saves ?? 0)}</span>
        </p>
        <p className="text-textDim">
          Посты: <span className="text-textMain">{formatNumber(metrics?.posts_count ?? 0)}</span>
        </p>
        <p className="text-textDim">
          Обновлено: <span className="text-textMain">{formatDate(metrics?.collected_at)}</span>
        </p>
      </div>
      {error ? <p className="mt-3 text-sm text-red-400">{error}</p> : null}
    </article>
  );
}
