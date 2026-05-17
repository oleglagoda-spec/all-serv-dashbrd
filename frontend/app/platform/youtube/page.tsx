"use client";

import { useCallback, useEffect, useState } from "react";

import PlatformAnalyticsPage from "@/components/PlatformAnalyticsPage";
import { getAccounts, getDashboardCharts, getDashboardSummary } from "@/lib/api";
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

export default function YouTubePage() {
  const [summary, setSummary] = useState<DashboardSummary>(emptySummary);
  const [charts, setCharts] = useState<ChartDataPoint[]>([]);
  const [accounts, setAccounts] = useState<SocialAccount[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [days, setDays] = useState(7);

  const loadData = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      const [summaryData, chartData, accountData] = await Promise.all([
        getDashboardSummary({ platform: "youtube", days }),
        getDashboardCharts({ platform: "youtube", days }),
        getAccounts("youtube"),
      ]);
      setSummary(summaryData);
      setCharts(chartData);
      setAccounts(accountData);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Не удалось загрузить аналитику YouTube");
    } finally {
      setLoading(false);
    }
  }, [days]);

  useEffect(() => {
    void loadData();
  }, [loadData]);

  useEffect(() => {
    const intervalId = window.setInterval(() => {
      void loadData();
    }, 60 * 60 * 1000);

    return () => window.clearInterval(intervalId);
  }, [loadData]);

  if (loading) return <p className="text-sm text-textDim">Загрузка аналитики YouTube...</p>;
  if (error) return <p className="text-sm text-red-400">{error}</p>;

  return (
    <PlatformAnalyticsPage
      platform="youtube"
      title="YouTube аналитика"
      subtitle="Показатели подключенных YouTube-каналов"
      accounts={accounts}
      summary={summary}
      chartsData={charts}
      days={days}
      onDaysChange={setDays}
      onRefresh={loadData}
    />
  );
}
