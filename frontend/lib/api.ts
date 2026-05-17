import { ChartDataPoint, DashboardSummary, MetricSnapshot, Platform, SocialAccount } from "@/lib/types";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

type DashboardFilters = {
  platform?: Platform;
  days?: number;
  accountIds?: number[];
};

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers ?? {}),
    },
    cache: "no-store",
  });

  if (!response.ok) {
    let detail = "Request failed";
    try {
      const data = await response.json();
      detail = data.detail ?? detail;
    } catch {
      detail = response.statusText || detail;
    }
    throw new Error(detail);
  }

  if (response.status === 204) {
    return null as T;
  }

  return (await response.json()) as T;
}

function buildDashboardQuery(filters?: DashboardFilters) {
  const params = new URLSearchParams();

  if (filters?.platform) {
    params.set("platform", filters.platform);
  }

  if (filters?.days) {
    params.set("days", String(filters.days));
  }

  if (filters?.accountIds?.length) {
    for (const id of filters.accountIds) {
      params.append("account_ids", String(id));
    }
  }

  const query = params.toString();
  return query ? `?${query}` : "";
}

export function buildReportExportUrl(
  format: "csv" | "pdf",
  filters?: DashboardFilters,
) {
  const params = new URLSearchParams();
  params.set("format", format);
  if (filters?.platform) {
    params.set("platform", filters.platform);
  }
  if (filters?.days) {
    params.set("days", String(filters.days));
  }
  if (filters?.accountIds?.length) {
    for (const id of filters.accountIds) {
      params.append("account_ids", String(id));
    }
  }
  return `${API_BASE_URL}/api/reports/export?${params.toString()}`;
}

export function getAccounts(platform?: Platform) {
  const params = platform ? `?platform=${platform}` : "";
  return request<SocialAccount[]>(`/api/accounts${params}`);
}

export function addAccount(url: string) {
  return request<SocialAccount>("/api/accounts", {
    method: "POST",
    body: JSON.stringify({ url }),
  });
}

export function deleteAccount(id: number) {
  return request<null>(`/api/accounts/${id}`, {
    method: "DELETE",
  });
}

export function getDashboardSummary(filters?: DashboardFilters) {
  const params = buildDashboardQuery(filters);
  return request<DashboardSummary>(`/api/dashboard/summary${params}`);
}

export function getDashboardCharts(filters?: DashboardFilters) {
  const params = buildDashboardQuery(filters);
  return request<ChartDataPoint[]>(`/api/dashboard/charts${params}`);
}

export function getAccountMetrics(id: number) {
  return request<MetricSnapshot[]>(`/api/accounts/${id}/metrics`);
}
