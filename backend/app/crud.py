import os
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from sqlalchemy import and_, or_, select
from sqlalchemy.orm import Session, selectinload

from app.models import MetricSnapshot, SocialAccount, User
from app.services.mock_metrics_service import generate_metric_snapshots

try:
    APP_TZ = ZoneInfo(os.getenv("APP_TIMEZONE", "Europe/Moscow"))
except ZoneInfoNotFoundError:
    APP_TZ = timezone(timedelta(hours=3))


class AccountAlreadyExistsError(ValueError):
    pass


def get_demo_user(db: Session):
    query = select(User).where(User.email == "demo@socialmetrics.local")
    return db.scalar(query)


def create_demo_user_if_not_exists(db: Session):
    user = get_demo_user(db)
    if user:
        return user

    user = User(email="demo@socialmetrics.local")
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def get_account_by_id(db: Session, account_id: int):
    query = (
        select(SocialAccount)
        .where(SocialAccount.id == account_id)
        .options(selectinload(SocialAccount.metric_snapshots))
    )
    return db.scalar(query)


def _period_bounds(days: int | None):
    normalized_days = max(days or 7, 1)
    end_day: date = datetime.now(APP_TZ).date() - timedelta(days=1)
    start_day: date = end_day - timedelta(days=normalized_days - 1)
    return start_day, end_day


def _sorted_snapshots(account: SocialAccount):
    return sorted(account.metric_snapshots, key=lambda snapshot: snapshot.collected_at)


def _split_period_snapshots(account: SocialAccount, days: int | None = None):
    start_day, end_day = _period_bounds(days)
    all_snapshots = _sorted_snapshots(account)
    eligible = [snapshot for snapshot in all_snapshots if snapshot.collected_at.date() <= end_day]

    baseline = None
    for snapshot in eligible:
        if snapshot.collected_at.date() < start_day:
            baseline = snapshot

    period = [
        snapshot
        for snapshot in eligible
        if start_day <= snapshot.collected_at.date() <= end_day
    ]

    return baseline, period


def _delta(current: int, previous: int):
    return max(current - previous, 0)


def list_accounts(
    db: Session,
    user_id: int,
    platform: str | None = None,
    account_ids: list[int] | None = None,
):
    query = (
        select(SocialAccount)
        .where(SocialAccount.user_id == user_id)
        .order_by(SocialAccount.created_at.desc())
        .options(selectinload(SocialAccount.metric_snapshots))
    )
    if platform:
        query = query.where(SocialAccount.platform == platform)
    if account_ids:
        query = query.where(SocialAccount.id.in_(account_ids))
    return list(db.scalars(query).all())


def create_account(db: Session, user_id: int, platform_data: dict):
    username = platform_data["username"].lower()
    profile_url = platform_data["profile_url"].rstrip("/")

    duplicate_query = select(SocialAccount).where(
        and_(
            SocialAccount.user_id == user_id,
            or_(
                SocialAccount.profile_url == profile_url,
                and_(
                    SocialAccount.platform == platform_data["platform"],
                    SocialAccount.username == username,
                ),
            ),
        )
    )
    if db.scalar(duplicate_query):
        raise AccountAlreadyExistsError("Account already exists")

    account = SocialAccount(
        user_id=user_id,
        platform=platform_data["platform"],
        display_name=platform_data["display_name"],
        profile_url=profile_url,
        external_id=platform_data["external_id"],
        username=username,
    )
    db.add(account)
    db.flush()

    snapshots = generate_metric_snapshots(account)
    db.add_all(snapshots)
    db.commit()
    db.refresh(account)

    return get_account_by_id(db, account.id)


def delete_account(db: Session, user_id: int, account_id: int):
    account = db.scalar(
        select(SocialAccount).where(
            and_(SocialAccount.user_id == user_id, SocialAccount.id == account_id)
        )
    )
    if not account:
        return None

    db.delete(account)
    db.commit()
    return account


def get_account_metrics(db: Session, user_id: int, account_id: int):
    account = db.scalar(
        select(SocialAccount).where(
            and_(SocialAccount.user_id == user_id, SocialAccount.id == account_id)
        )
    )
    if not account:
        return None

    metrics_query = (
        select(MetricSnapshot)
        .where(MetricSnapshot.social_account_id == account_id)
        .order_by(MetricSnapshot.collected_at.asc())
    )
    return list(db.scalars(metrics_query).all())


def get_dashboard_summary(
    db: Session,
    user_id: int,
    platform: str | None = None,
    days: int | None = None,
    account_ids: list[int] | None = None,
):
    accounts = list_accounts(db, user_id, platform=platform, account_ids=account_ids)

    total_followers = 0
    total_views = 0
    total_likes = 0
    total_comments = 0
    total_shares = 0
    total_saves = 0

    for account in accounts:
        baseline, period = _split_period_snapshots(account, days=days)
        if not period:
            continue

        last_snapshot = period[-1]
        base_followers = baseline.followers_count if baseline else 0
        base_views = baseline.total_views if baseline else 0
        base_likes = baseline.total_likes if baseline else 0
        base_comments = baseline.total_comments if baseline else 0
        base_shares = baseline.total_shares if baseline else 0
        base_saves = baseline.total_saves if baseline else 0

        total_followers += _delta(last_snapshot.followers_count, base_followers)
        total_views += _delta(last_snapshot.total_views, base_views)
        total_likes += _delta(last_snapshot.total_likes, base_likes)
        total_comments += _delta(last_snapshot.total_comments, base_comments)
        total_shares += _delta(last_snapshot.total_shares, base_shares)
        total_saves += _delta(last_snapshot.total_saves, base_saves)

    return {
        "total_accounts": len(accounts),
        "total_followers": total_followers,
        "total_views": total_views,
        "total_likes": total_likes,
        "total_comments": total_comments,
        "total_shares": total_shares,
        "total_saves": total_saves,
    }


def get_dashboard_charts(
    db: Session,
    user_id: int,
    platform: str | None = None,
    days: int | None = None,
    account_ids: list[int] | None = None,
):
    accounts = list_accounts(db, user_id, platform=platform, account_ids=account_ids)
    start_day, end_day = _period_bounds(days)

    grouped = defaultdict(
        lambda: {
            "followers": 0,
            "views": 0,
            "likes": 0,
            "comments": 0,
            "shares": 0,
            "saves": 0,
        }
    )

    for account in accounts:
        snapshots = [
            snapshot
            for snapshot in _sorted_snapshots(account)
            if snapshot.collected_at.date() <= end_day
        ]

        previous = None
        for snapshot in snapshots:
            day = snapshot.collected_at.date()
            if day < start_day:
                previous = snapshot
                continue
            if day > end_day:
                break

            prev_followers = previous.followers_count if previous else 0
            prev_views = previous.total_views if previous else 0
            prev_likes = previous.total_likes if previous else 0
            prev_comments = previous.total_comments if previous else 0
            prev_shares = previous.total_shares if previous else 0
            prev_saves = previous.total_saves if previous else 0

            date_key = day.isoformat()
            grouped[date_key]["followers"] += _delta(snapshot.followers_count, prev_followers)
            grouped[date_key]["views"] += _delta(snapshot.total_views, prev_views)
            grouped[date_key]["likes"] += _delta(snapshot.total_likes, prev_likes)
            grouped[date_key]["comments"] += _delta(snapshot.total_comments, prev_comments)
            grouped[date_key]["shares"] += _delta(snapshot.total_shares, prev_shares)
            grouped[date_key]["saves"] += _delta(snapshot.total_saves, prev_saves)

            previous = snapshot

    chart_data = []
    for date_key in sorted(grouped.keys()):
        metrics = grouped[date_key]
        chart_data.append({
            "date": date_key,
            "followers": metrics["followers"],
            "views": metrics["views"],
            "likes": metrics["likes"],
            "comments": metrics["comments"],
            "shares": metrics["shares"],
            "saves": metrics["saves"],
        })

    return chart_data
