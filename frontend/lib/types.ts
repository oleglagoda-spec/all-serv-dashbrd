export type Platform = "youtube" | "tiktok" | "instagram";

export type MetricSnapshot = {
  id: number;
  social_account_id: number;
  followers_count: number;
  total_views: number;
  total_likes: number;
  total_comments: number;
  total_shares: number;
  total_saves: number;
  posts_count: number;
  collected_at: string;
};

export type SocialAccount = {
  id: number;
  platform: Platform;
  display_name: string;
  username: string;
  profile_url: string;
  external_id: string;
  created_at: string;
  updated_at: string;
  latest_snapshot?: MetricSnapshot | null;
};

export type DashboardSummary = {
  total_accounts: number;
  total_followers: number;
  total_views: number;
  total_likes: number;
  total_comments: number;
  total_shares: number;
  total_saves: number;
};

export type ChartDataPoint = {
  date: string;
  followers: number;
  views: number;
  likes: number;
  comments: number;
  shares: number;
  saves: number;
};

export type TimeRangeOption = {
  label: string;
  days: number;
};
