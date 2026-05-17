import { Platform } from "@/lib/types";

export function formatNumber(value: number) {
  return new Intl.NumberFormat("ru-RU").format(value || 0);
}

export function formatDate(value?: string | null) {
  if (!value) return "-";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "-";
  return new Intl.DateTimeFormat("ru-RU", {
    year: "numeric",
    month: "short",
    day: "numeric",
  }).format(date);
}

export function formatPlatformName(platform: Platform) {
  if (platform === "youtube") return "YouTube";
  if (platform === "tiktok") return "TikTok";
  return "Instagram";
}
