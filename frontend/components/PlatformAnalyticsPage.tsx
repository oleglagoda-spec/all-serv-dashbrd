"use client";

import AccountCard from "@/components/AccountCard";
import FollowersChart from "@/components/FollowersChart";
import MetricCard from "@/components/MetricCard";
import PeriodSelector from "@/components/PeriodSelector";
import PlatformPageHeader from "@/components/PlatformPageHeader";
import ViewsChart from "@/components/ViewsChart";
import { buildReportExportUrl } from "@/lib/api";
import { formatNumber } from "@/lib/formatters";
import { ChartDataPoint, DashboardSummary, Platform, SocialAccount } from "@/lib/types";

type Props = {
  platform: Platform;
  title: string;
  subtitle: string;
  accounts: SocialAccount[];
  summary: DashboardSummary;
  chartsData: ChartDataPoint[];
  days: number;
  onDaysChange: (days: number) => void;
  onRefresh: () => Promise<void>;
};

const platformIcons = {
  youtube: "▶️",
  tiktok: "♪",
  instagram: "◎",
};

export default function PlatformAnalyticsPage({
  platform,
  title,
  subtitle,
  accounts,
  summary,
  chartsData,
  days,
  onDaysChange,
  onRefresh,
}: Props) {
  const totalAccountsLabel =
    platform === "youtube"
      ? "Всего YouTube-каналов"
      : platform === "tiktok"
        ? "Всего TikTok-профилей"
        : "Всего Instagram-профилей";

  const followersLabel = platform === "youtube" ? "Всего подписчиков (subscribers)" : "Всего подписчиков";
  const viewsLabel = platform === "instagram" ? "Общий охват / просмотры" : "Общие просмотры";

  return (
    <div className="space-y-6">
      <PlatformPageHeader title={title} subtitle={subtitle} />

      <section className="soft-card rounded-xl2 border border-line bg-panel p-4 shadow-panel">
        <div className="flex flex-col gap-3 md:flex-row md:items-center md:justify-between">
          <PeriodSelector value={days} onChange={onDaysChange} />
          <div className="flex flex-wrap gap-2">
            <a
              className="soft-button rounded-lg border border-line bg-panelSoft px-3 py-2 text-sm text-textDim hover:text-textMain"
              href={buildReportExportUrl("csv", { platform, days })}
            >
              Экспорт CSV
            </a>
            <a
              className="soft-button rounded-lg border border-line bg-panelSoft px-3 py-2 text-sm text-textDim hover:text-textMain"
              href={buildReportExportUrl("pdf", { platform, days })}
            >
              Экспорт PDF
            </a>
          </div>
        </div>
      </section>

      <section className="soft-card rounded-xl2 border border-line bg-panel p-5 shadow-panel">
        <h2 className="mb-3 text-lg font-semibold text-textMain">Список аккаунтов ({accounts.length})</h2>
        <div className="max-h-56 space-y-2 overflow-y-auto pr-1">
          {accounts.length === 0 ? (
            <p className="text-sm text-textDim">Пока нет добавленных аккаунтов.</p>
          ) : (
            accounts.map((account) => {
              const active = account.latest_snapshot;
              return (
                <div key={account.id} className="flex items-center justify-between rounded-lg border border-line bg-panelSoft px-3 py-2">
                  <div className="min-w-0">
                    <p className="truncate text-sm font-medium text-textMain">
                      {platformIcons[account.platform]} {account.display_name}
                    </p>
                    <p className="truncate text-xs text-textDim">@{account.username}</p>
                  </div>
                  <p className="ml-3 whitespace-nowrap text-xs text-textDim">
                    {formatNumber(active?.followers_count ?? 0)}
                  </p>
                </div>
              );
            })
          )}
        </div>
      </section>

      <section className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <MetricCard label={totalAccountsLabel} value={formatNumber(summary.total_accounts)} />
        <MetricCard label={followersLabel} value={formatNumber(summary.total_followers)} />
        <MetricCard label={viewsLabel} value={formatNumber(summary.total_views)} />
        <MetricCard label="Лайки" value={formatNumber(summary.total_likes)} />
        <MetricCard label="Комментарии" value={formatNumber(summary.total_comments)} />
        <MetricCard label="Репосты" value={formatNumber(summary.total_shares)} />
        {platform === "instagram" ? (
          <MetricCard label="Сохранения" value={formatNumber(summary.total_saves)} />
        ) : null}
      </section>

      <section className="grid grid-cols-1 gap-4 xl:grid-cols-2">
        <ViewsChart data={chartsData} dataKey="views" title={platform === "instagram" ? "Охват / просмотры по дням" : "Просмотры по дням"} />
        <FollowersChart
          data={chartsData}
          dataKey={platform === "tiktok" ? "likes" : platform === "instagram" ? "saves" : "followers"}
          title={
            platform === "youtube"
              ? "Подписчики по дням"
              : platform === "tiktok"
                ? "Лайки по дням"
                : "Сохранения по дням"
          }
        />
      </section>

      <section className="space-y-3">
        <h2 className="text-xl font-semibold text-textMain">Карточки аккаунтов</h2>
        {accounts.length === 0 ? (
          <div className="rounded-xl2 border border-dashed border-line bg-panel p-6 text-sm text-textDim">
            Нет подключенных аккаунтов в этом разделе.
          </div>
        ) : (
          accounts.map((account) => <AccountCard key={account.id} account={account} onDeleted={onRefresh} />)
        )}
      </section>
    </div>
  );
}
