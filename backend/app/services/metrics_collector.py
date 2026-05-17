import logging
import os
import random
from dataclasses import dataclass
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models import MetricSnapshot, SocialAccount
from app.services.instagram_service import fetch_account_metrics as fetch_instagram_metrics
from app.services.tiktok_service import fetch_account_metrics as fetch_tiktok_metrics
from app.services.youtube_service import fetch_account_metrics as fetch_youtube_metrics

logger = logging.getLogger(__name__)


@dataclass
class CollectedTotals:
    followers_count: int
    total_views: int
    total_likes: int
    total_comments: int
    total_shares: int
    total_saves: int
    posts_count: int


def _safe_daily_delta(current: int, previous: int):
    return max(current - previous, 0)


def _mock_collect(account: SocialAccount, previous: MetricSnapshot | None):
    seed = f"{account.platform}:{account.external_id}:{datetime.utcnow().date().isoformat()}"
    rng = random.Random(seed)

    base_followers = previous.followers_count if previous else rng.randint(1000, 10000)
    base_views = previous.total_views if previous else base_followers * rng.randint(80, 200)
    base_likes = previous.total_likes if previous else int(base_views * rng.uniform(0.05, 0.09))
    base_comments = previous.total_comments if previous else int(base_likes * rng.uniform(0.03, 0.09))
    base_shares = previous.total_shares if previous else int(base_likes * rng.uniform(0.01, 0.04))
    base_saves = previous.total_saves if previous else 0
    base_posts = previous.posts_count if previous else rng.randint(20, 300)

    add_followers = rng.randint(5, 180)
    add_views = rng.randint(700, 150000)
    add_likes = int(add_views * rng.uniform(0.03, 0.12))
    add_comments = int(max(add_likes, 1) * rng.uniform(0.02, 0.1))
    add_shares = int(max(add_likes, 1) * rng.uniform(0.01, 0.07))
    add_saves = int(max(add_likes, 1) * rng.uniform(0.01, 0.06)) if account.platform == "instagram" else 0
    add_posts = rng.randint(0, 2)

    return CollectedTotals(
        followers_count=base_followers + add_followers,
        total_views=base_views + add_views,
        total_likes=base_likes + add_likes,
        total_comments=base_comments + add_comments,
        total_shares=base_shares + add_shares,
        total_saves=base_saves + add_saves,
        posts_count=base_posts + add_posts,
    )


def _real_collect(account: SocialAccount):
    if account.platform == "youtube":
        return fetch_youtube_metrics(account)
    if account.platform == "tiktok":
        return fetch_tiktok_metrics(account)
    if account.platform == "instagram":
        return fetch_instagram_metrics(account)
    raise ValueError(f"Unsupported platform {account.platform}")


def _normalize_real(real_data: dict, previous: MetricSnapshot | None):
    prev_likes = previous.total_likes if previous else 0
    prev_comments = previous.total_comments if previous else 0
    prev_shares = previous.total_shares if previous else 0
    prev_saves = previous.total_saves if previous else 0

    total_views = int(real_data.get("total_views", 0) or 0)
    followers = int(real_data.get("followers_count", 0) or 0)
    posts_count = int(real_data.get("posts_count", previous.posts_count if previous else 0) or 0)

    likes_from_api = real_data.get("total_likes")
    comments_from_api = real_data.get("total_comments")
    shares_from_api = real_data.get("total_shares")
    saves_from_api = real_data.get("total_saves")

    total_likes = int(likes_from_api) if likes_from_api is not None else max(prev_likes, int(total_views * 0.07))
    total_comments = int(comments_from_api) if comments_from_api is not None else max(prev_comments, int(total_likes * 0.07))
    total_shares = int(shares_from_api) if shares_from_api is not None else max(prev_shares, int(total_likes * 0.03))
    total_saves = int(saves_from_api) if saves_from_api is not None else prev_saves

    return CollectedTotals(
        followers_count=followers,
        total_views=total_views,
        total_likes=total_likes,
        total_comments=total_comments,
        total_shares=total_shares,
        total_saves=total_saves,
        posts_count=posts_count,
    )


def collect_for_account(account: SocialAccount, previous: MetricSnapshot | None):
    mode = os.getenv("METRICS_SOURCE", "mock").lower()

    if mode in {"real", "auto"}:
        try:
            real_data = _real_collect(account)
            return _normalize_real(real_data, previous)
        except Exception as exc:
            if mode == "real":
                raise
            logger.warning("Real provider failed for %s:%s. Falling back to mock. %s", account.platform, account.username, exc)

    return _mock_collect(account, previous)


def collect_metrics_for_all_accounts(db: Session):
    accounts = db.scalars(
        select(SocialAccount)
        .options(selectinload(SocialAccount.metric_snapshots))
    ).all()

    created = 0
    for account in accounts:
        sorted_snapshots = sorted(account.metric_snapshots, key=lambda snapshot: snapshot.collected_at)
        previous = sorted_snapshots[-1] if sorted_snapshots else None
        totals = collect_for_account(account, previous)

        snapshot = MetricSnapshot(
            social_account_id=account.id,
            followers_count=totals.followers_count,
            total_views=totals.total_views,
            total_likes=totals.total_likes,
            total_comments=totals.total_comments,
            total_shares=totals.total_shares,
            total_saves=totals.total_saves,
            daily_followers=_safe_daily_delta(totals.followers_count, previous.followers_count if previous else 0),
            daily_views=_safe_daily_delta(totals.total_views, previous.total_views if previous else 0),
            daily_likes=_safe_daily_delta(totals.total_likes, previous.total_likes if previous else 0),
            daily_comments=_safe_daily_delta(totals.total_comments, previous.total_comments if previous else 0),
            daily_shares=_safe_daily_delta(totals.total_shares, previous.total_shares if previous else 0),
            daily_saves=_safe_daily_delta(totals.total_saves, previous.total_saves if previous else 0),
            posts_count=totals.posts_count,
            collected_at=datetime.utcnow(),
        )
        db.add(snapshot)
        created += 1

    db.commit()
    return created