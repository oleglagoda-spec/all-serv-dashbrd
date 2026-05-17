import os
from datetime import date, datetime, time, timedelta, timezone
import random
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from app.models import MetricSnapshot, SocialAccount

try:
    APP_TZ = ZoneInfo(os.getenv("APP_TIMEZONE", "Europe/Moscow"))
except ZoneInfoNotFoundError:
    APP_TZ = timezone(timedelta(hours=3))


def _base_values(platform: str, seed_source: str):
    rng = random.Random(seed_source)

    if platform == "youtube":
        followers = rng.randint(1200, 25000)
        views = followers * rng.randint(80, 220)
        posts = rng.randint(20, 350)
    elif platform == "tiktok":
        followers = rng.randint(900, 18000)
        views = followers * rng.randint(150, 420)
        posts = rng.randint(30, 550)
    else:
        followers = rng.randint(800, 20000)
        views = followers * rng.randint(30, 120)
        posts = rng.randint(40, 450)

    return rng, followers, views, posts


def generate_metric_snapshots(account: SocialAccount, days: int = 30):
    rng, followers, views, posts_count = _base_values(account.platform, f"{account.platform}:{account.external_id}")

    snapshots: list[MetricSnapshot] = []
    end_day: date = datetime.now(APP_TZ).date() - timedelta(days=1)
    start_day = end_day - timedelta(days=days - 1)
    start_date = datetime.combine(start_day, time(hour=12))

    total_likes = max(int(views * rng.uniform(0.03, 0.09)), 0)
    total_comments = max(int(total_likes * rng.uniform(0.03, 0.09)), 0)
    total_shares = max(int(total_likes * rng.uniform(0.01, 0.05)), 0)
    total_saves = (
        max(int(total_likes * rng.uniform(0.02, 0.07)), 0)
        if account.platform == "instagram"
        else 0
    )

    prev_followers = followers
    prev_views = views

    for day in range(days):
        growth_factor = 1 + rng.uniform(0.002, 0.028)
        views_growth_factor = 1 + rng.uniform(0.01, 0.08)

        followers = int(prev_followers * growth_factor)
        views = int(prev_views * views_growth_factor)

        daily_followers = max(followers - prev_followers, 0)
        daily_views = max(views - prev_views, 0)

        if rng.random() > 0.35:
            posts_count += rng.randint(0, 2)

        likes_add = int((daily_views + daily_followers * 20) * rng.uniform(0.04, 0.14))
        comments_add = int(max(likes_add, 1) * rng.uniform(0.03, 0.12))
        shares_add = int(max(likes_add, 1) * rng.uniform(0.01, 0.09))

        total_likes += max(likes_add, 0)
        total_comments += max(comments_add, 0)
        total_shares += max(shares_add, 0)

        if account.platform == "instagram":
            # Real Instagram saves are not always available and usually require connected business/creator accounts.
            saves_add = int(max(likes_add, 1) * rng.uniform(0.02, 0.08))
            total_saves += max(saves_add, 0)
        else:
            total_saves = 0

        snapshots.append(
            MetricSnapshot(
                social_account=account,
                followers_count=followers,
                total_views=views,
                total_likes=total_likes,
                total_comments=total_comments,
                total_shares=total_shares,
                total_saves=total_saves,
                daily_followers=daily_followers,
                daily_views=daily_views,
                daily_likes=max(likes_add, 0),
                daily_comments=max(comments_add, 0),
                daily_shares=max(shares_add, 0),
                daily_saves=max(saves_add, 0) if account.platform == "instagram" else 0,
                posts_count=posts_count,
                collected_at=start_date + timedelta(days=day),
            )
        )

        prev_followers = followers
        prev_views = views

    return snapshots
