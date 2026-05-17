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


def _snapshots_in_period(account: SocialAccount, days: int | None = None):
    start_day, end_day = _period_bounds(days)
    return [
        snapshot
        for snapshot in _sorted_snapshots(account)
        if start_day <= snapshot.collected_at.date() <= end_day
    ]


def _delta(current: int, previous: int):
    return max(current - previous, 0)


def _daily_or_delta(snapshot: MetricSnapshot, previous: MetricSnapshot | None, total_field: str, daily_field: str):
    daily_value = int(getattr(snapshot, daily_field, 0) or 0)
    if daily_value > 0:
        return daily_value

    prev_value = int(getattr(previous, total_field, 0) or 0) if previous else 0
    current_value = int(getattr(snapshot, total_field, 0) or 0)
    return _delta(current_value, prev_value)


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
        snapshots = _snapshots_in_period(account, days=days)
        previous = None
        all_snapshots = _sorted_snapshots(account)

        for snapshot in snapshots:
            if previous is None:
                previous_candidates = [s for s in all_snapshots if s.collected_at < snapshot.collected_at]
                previous = previous_candidates[-1] if previous_candidates else None

            total_followers += _daily_or_delta(snapshot, previous, "followers_count", "daily_followers")
            total_views += _daily_or_delta(snapshot, previous, "total_views", "daily_views")
            total_likes += _daily_or_delta(snapshot, previous, "total_likes", "daily_likes")
            total_comments += _daily_or_delta(snapshot, previous, "total_comments", "daily_comments")
            total_shares += _daily_or_delta(snapshot, previous, "total_shares", "daily_shares")
            total_saves += _daily_or_delta(snapshot, previous, "total_saves", "daily_saves")
            previous = snapshot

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
        all_snapshots = _sorted_snapshots(account)
        snapshots = _snapshots_in_period(account, days=days)

        for snapshot in snapshots:
            previous_candidates = [s for s in all_snapshots if s.collected_at < snapshot.collected_at]
            previous = previous_candidates[-1] if previous_candidates else None

            date_key = snapshot.collected_at.date().isoformat()
            grouped[date_key]["followers"] += _daily_or_delta(snapshot, previous, "followers_count", "daily_followers")
            grouped[date_key]["views"] += _daily_or_delta(snapshot, previous, "total_views", "daily_views")
            grouped[date_key]["likes"] += _daily_or_delta(snapshot, previous, "total_likes", "daily_likes")
            grouped[date_key]["comments"] += _daily_or_delta(snapshot, previous, "total_comments", "daily_comments")
            grouped[date_key]["shares"] += _daily_or_delta(snapshot, previous, "total_shares", "daily_shares")
            grouped[date_key]["saves"] += _daily_or_delta(snapshot, previous, "total_saves", "daily_saves")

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


def get_report_rows(
    db: Session,
    user_id: int,
    days: int,
    platform: str | None = None,
    account_ids: list[int] | None = None,
):
    accounts = list_accounts(db, user_id, platform=platform, account_ids=account_ids)
    rows = []

    for account in accounts:
        all_snapshots = _sorted_snapshots(account)
        snapshots = _snapshots_in_period(account, days=days)

        for snapshot in snapshots:
            previous_candidates = [s for s in all_snapshots if s.collected_at < snapshot.collected_at]
            previous = previous_candidates[-1] if previous_candidates else None

            rows.append({
                "date": snapshot.collected_at.date().isoformat(),
                "platform": account.platform,
                "account_id": account.id,
                "username": account.username,
                "display_name": account.display_name,
                "daily_followers": _daily_or_delta(snapshot, previous, "followers_count", "daily_followers"),
                "daily_views": _daily_or_delta(snapshot, previous, "total_views", "daily_views"),
                "daily_likes": _daily_or_delta(snapshot, previous, "total_likes", "daily_likes"),
                "daily_comments": _daily_or_delta(snapshot, previous, "total_comments", "daily_comments"),
                "daily_shares": _daily_or_delta(snapshot, previous, "total_shares", "daily_shares"),
                "daily_saves": _daily_or_delta(snapshot, previous, "total_saves", "daily_saves"),
            })

    return sorted(rows, key=lambda row: (row["date"], row["platform"], row["username"]))