"use client";

import { useCallback, useEffect, useMemo, useRef, useState } from "react";

import AddAccountForm from "@/components/AddAccountForm";
import FollowersChart from "@/components/FollowersChart";
import MetricCard from "@/components/MetricCard";
import PeriodSelector from "@/components/PeriodSelector";
import PlatformSummaryCard from "@/components/PlatformSummaryCard";
import ViewsChart from "@/components/ViewsChart";
import {
  buildReportExportUrl,
  getAccounts,
  getDashboardCharts,
  getDashboardSummary,
} from "@/lib/api";
import { formatNumber } from "@/lib/formatters";
import { ChartDataPoint, DashboardSummary, SocialAccount } from "@/lib/types";

const emptySummary: DashboardSummary = {
  total_accounts: 0,
  total_followers: 0,
  total_views: 0,
  total_likes: 0,
  total_comments: 0,
  total_shares: 0,
  total_saves: 0,
};

const platformTitles = {
  youtube: "▶️ YouTube",
  tiktok: "♪ TikTok",
  instagram: "◎ Instagram",
};

function sameIds(a: number[], b: number[]) {
  if (a.length !== b.length) return false;
  return a.every((value, index) => value === b[index]);
}

export default function DashboardPage() {
  const [summary, setSummary] = useState<DashboardSummary>(emptySummary);
  const [charts, setCharts] = useState<ChartDataPoint[]>([]);
  const [accounts, setAccounts] = useState<SocialAccount[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const [days, setDays] = useState(7);
  const [pickerOpen, setPickerOpen] = useState(false);
  const [draftSelectedIds, setDraftSelectedIds] = useState<number[]>([]);
  const [selectedAccountIds, setSelectedAccountIds] = useState<number[]>([]);

  const firstLoadRef = useRef(true);
  const inFlightRef = useRef(false);

  const loadData = useCallback(async () => {
    if (inFlightRef.current) return;
    inFlightRef.current = true;

    try {
      setError(null);
      if (firstLoadRef.current) {
        setLoading(true);
      }

      const filters = {
        days,
        accountIds: selectedAccountIds.length ? selectedAccountIds : undefined,
      };

      const [summaryData, chartData, accountData] = await Promise.all([
        getDashboardSummary(filters),
        getDashboardCharts(filters),
        getAccounts(),
      ]);

      setSummary(summaryData);
      setCharts(chartData);
      setAccounts(accountData);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Не удалось загрузить дашборд");
    } finally {
      if (firstLoadRef.current) {
        setLoading(false);
        firstLoadRef.current = false;
      }
      inFlightRef.current = false;
    }
  }, [days, selectedAccountIds]);

  useEffect(() => {
    void loadData();
  }, [loadData]);

  useEffect(() => {
    const intervalId = window.setInterval(() => {
      void loadData();
    }, 60 * 60 * 1000);

    return () => window.clearInterval(intervalId);
  }, [loadData]);

  useEffect(() => {
    const availableIds = new Set(accounts.map((account) => account.id));
    setSelectedAccountIds((prev) => {
      const next = prev.filter((id) => availableIds.has(id));
      return sameIds(prev, next) ? prev : next;
    });
    setDraftSelectedIds((prev) => {
      const next = prev.filter((id) => availableIds.has(id));
      return sameIds(prev, next) ? prev : next;
    });
  }, [accounts]);

  const perPlatform = useMemo(() => {
    const map = {
      youtube: { accounts: 0, followers: 0, views: 0, likes: 0, comments: 0 },
      tiktok: { accounts: 0, followers: 0, views: 0, likes: 0, comments: 0 },
      instagram: { accounts: 0, followers: 0, views: 0, likes: 0, comments: 0 },
    };

    for (const account of accounts) {
      const latest = account.latest_snapshot;
      map[account.platform].accounts += 1;
      map[account.platform].followers += latest?.followers_count ?? 0;
      map[account.platform].views += latest?.total_views ?? 0;
      map[account.platform].likes += latest?.total_likes ?? 0;
      map[account.platform].comments += latest?.total_comments ?? 0;
    }
    return map;
  }, [accounts]);

  const groupedAccounts = useMemo(() => {
    return {
      youtube: accounts.filter((account) => account.platform === "youtube"),
      tiktok: accounts.filter((account) => account.platform === "tiktok"),
      instagram: accounts.filter((account) => account.platform === "instagram"),
    };
  }, [accounts]);

  function toggleDraftAccount(id: number) {
    setDraftSelectedIds((prev) => {
      if (prev.includes(id)) {
        return prev.filter((item) => item !== id);
      }
      return [...prev, id];
    });
  }

  function applySelectedAccounts() {
    setSelectedAccountIds(draftSelectedIds);
    setPickerOpen(false);
  }

  function resetSelectedAccounts() {
    setDraftSelectedIds([]);
    setSelectedAccountIds([]);
    setPickerOpen(false);
  }

  const selectedCount = selectedAccountIds.length;
  const exportFilters = {
    days,
    accountIds: selectedAccountIds.length ? selectedAccountIds : undefined,
  };

  return (
    <div className="space-y-6">
      <header>
        <h1 className="text-2xl font-semibold text-textMain md:text-3xl">Social Metrics Dashboard</h1>
        <p className="mt-2 text-sm text-textDim">Обзор подключенных аккаунтов и метрик по выбранному периоду</p>
      </header>

      <AddAccountForm onAdded={loadData} />

      <section className="rounded-xl2 border border-line bg-panel p-4 shadow-panel">
        <div className="flex flex-col gap-3 md:flex-row md:items-center md:justify-between">
          <PeriodSelector value={days} onChange={setDays} />
          <div className="flex flex-wrap gap-2">
            <a
              className="soft-button rounded-lg border border-line bg-panelSoft px-3 py-2 text-sm text-textDim hover:text-textMain"
              href={buildReportExportUrl("csv", exportFilters)}
            >
              Экспорт CSV
            </a>
            <a
              className="soft-button rounded-lg border border-line bg-panelSoft px-3 py-2 text-sm text-textDim hover:text-textMain"
              href={buildReportExportUrl("pdf", exportFilters)}
            >
              Экспорт PDF
            </a>
            <button
              onClick={() => {
                setDraftSelectedIds(selectedAccountIds);
                setPickerOpen((prev) => !prev);
              }}
              className="soft-button rounded-lg border border-line bg-panelSoft px-3 py-2 text-sm text-textMain hover:border-accent"
            >
              Выбрать аккаунты
            </button>
            {selectedCount > 0 ? (
              <button
                onClick={resetSelectedAccounts}
                className="soft-button rounded-lg border border-line bg-panelSoft px-3 py-2 text-sm text-textDim hover:text-textMain"
              >
                Сбросить выбор
              </button>
            ) : null}
          </div>
        </div>

        {selectedCount > 0 ? (
          <p className="mt-3 text-sm text-accent">Выбрано аккаунтов: {selectedCount}</p>
        ) : (
          <p className="mt-3 text-sm text-textDim">Сейчас показываются все аккаунты</p>
        )}

        {pickerOpen ? (
          <div className="mt-4 rounded-xl border border-line bg-panelSoft p-4">
            <div className="grid grid-cols-1 gap-3 md:grid-cols-3">
              {(["youtube", "tiktok", "instagram"] as const).map((platform) => (
                <div key={platform} className="rounded-lg border border-line bg-panel p-3">
                  <h3 className="mb-2 text-sm font-semibold text-textMain">{platformTitles[platform]}</h3>
                  <div className="max-h-48 space-y-2 overflow-y-auto pr-1">
                    {groupedAccounts[platform].length === 0 ? (
                      <p className="text-xs text-textDim">Нет аккаунтов</p>
                    ) : (
                      groupedAccounts[platform].map((account) => {
                        const active = draftSelectedIds.includes(account.id);
                        return (
                          <button
                            key={account.id}
                            onClick={() => toggleDraftAccount(account.id)}
                            className={`soft-button block w-full rounded-md border px-2 py-2 text-left text-xs ${
                              active
                                ? "border-accent bg-accent/10 text-textMain"
                                : "border-line bg-panelSoft text-textDim hover:text-textMain"
                            }`}
                          >
                            <p className="font-medium">{account.display_name}</p>
                            <p>@{account.username}</p>
                          </button>
                        );
                      })
                    )}
                  </div>
                </div>
              ))}
            </div>

            <div className="mt-4 flex justify-end gap-2">
              <button
                onClick={() => setPickerOpen(false)}
                className="soft-button rounded-lg border border-line bg-panel px-3 py-2 text-sm text-textDim hover:text-textMain"
              >
                Отмена
              </button>
              <button
                onClick={applySelectedAccounts}
                className="soft-button rounded-lg bg-accent px-3 py-2 text-sm font-semibold text-bg"
              >
                Принять
              </button>
            </div>
          </div>
        ) : null}
      </section>

      {loading ? <p className="text-sm text-textDim">Загрузка дашборда...</p> : null}
      {error ? <p className="text-sm text-red-400">{error}</p> : null}

      <section className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <MetricCard label="Аккаунтов" value={formatNumber(summary.total_accounts)} />
        <MetricCard label="Подписчики" value={formatNumber(summary.total_followers)} />
        <MetricCard label="Просмотры" value={formatNumber(summary.total_views)} />
        <MetricCard label="Лайки" value={formatNumber(summary.total_likes)} />
        <MetricCard label="Комментарии" value={formatNumber(summary.total_comments)} />
        <MetricCard label="Репосты" value={formatNumber(summary.total_shares)} />
        <MetricCard label="Сохранения" value={formatNumber(summary.total_saves)} />
      </section>

      <section className="grid grid-cols-1 gap-4 xl:grid-cols-2">
        <ViewsChart data={charts} title="Просмотры по дням" />
        <FollowersChart data={charts} title="Рост подписчиков по дням" />
      </section>

      <section>
        <h2 className="mb-3 text-xl font-semibold text-textMain">Сводка по платформам</h2>
        <div className="grid grid-cols-1 gap-4 lg:grid-cols-3">
          <PlatformSummaryCard platform="youtube" {...perPlatform.youtube} />
          <PlatformSummaryCard platform="tiktok" {...perPlatform.tiktok} />
          <PlatformSummaryCard platform="instagram" {...perPlatform.instagram} />
        </div>
      </section>
    </div>
  );
}
