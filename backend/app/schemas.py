from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class AccountCreate(BaseModel):
    url: str


class MetricSnapshotRead(BaseModel):
    id: int
    social_account_id: int
    followers_count: int
    total_views: int
    total_likes: int
    total_comments: int
    total_shares: int
    total_saves: int
    daily_followers: int
    daily_views: int
    daily_likes: int
    daily_comments: int
    daily_shares: int
    daily_saves: int
    posts_count: int
    collected_at: datetime

    model_config = {"from_attributes": True}


class SocialAccountRead(BaseModel):
    id: int
    platform: str
    display_name: str
    username: str
    profile_url: str
    external_id: str
    created_at: datetime
    updated_at: datetime
    latest_snapshot: Optional[MetricSnapshotRead] = None

    model_config = {"from_attributes": True}


class DashboardSummary(BaseModel):
    total_accounts: int
    total_followers: int
    total_views: int
    total_likes: int
    total_comments: int
    total_shares: int
    total_saves: int


class ChartDataPoint(BaseModel):
    date: str
    followers: int
    views: int
    likes: int
    comments: int
    shares: int
    saves: int
