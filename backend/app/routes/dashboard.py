from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app import crud, schemas
from app.database import get_db

router = APIRouter(tags=["dashboard"])
VALID_PLATFORMS = {"youtube", "tiktok", "instagram"}


def _validate_platform_filter(platform: str | None):
    if platform and platform not in VALID_PLATFORMS:
        raise HTTPException(status_code=400, detail="Invalid platform filter")


@router.get("/summary", response_model=schemas.DashboardSummary)
def get_summary(
    platform: str | None = Query(default=None),
    days: int = Query(default=7, ge=1, le=365),
    account_ids: list[int] | None = Query(default=None),
    db: Session = Depends(get_db),
):
    _validate_platform_filter(platform)
    demo_user = crud.create_demo_user_if_not_exists(db)
    return crud.get_dashboard_summary(
        db,
        demo_user.id,
        platform=platform,
        days=days,
        account_ids=account_ids,
    )


@router.get("/charts", response_model=list[schemas.ChartDataPoint])
def get_charts(
    platform: str | None = Query(default=None),
    days: int = Query(default=7, ge=1, le=365),
    account_ids: list[int] | None = Query(default=None),
    db: Session = Depends(get_db),
):
    _validate_platform_filter(platform)
    demo_user = crud.create_demo_user_if_not_exists(db)
    return crud.get_dashboard_charts(
        db,
        demo_user.id,
        platform=platform,
        days=days,
        account_ids=account_ids,
    )
