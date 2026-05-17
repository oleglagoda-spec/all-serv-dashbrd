from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app import crud, schemas
from app.database import get_db
from app.services.platform_detector import PlatformDetectorError, detect_platform_data

router = APIRouter(tags=["accounts"])
VALID_PLATFORMS = {"youtube", "tiktok", "instagram"}


def _validate_platform_filter(platform: str | None):
    if platform and platform not in VALID_PLATFORMS:
        raise HTTPException(status_code=400, detail="Invalid platform filter")


@router.post("", response_model=schemas.SocialAccountRead, status_code=status.HTTP_201_CREATED)
def create_account(payload: schemas.AccountCreate, db: Session = Depends(get_db)):
    raw_url = (payload.url or "").strip()
    if not raw_url:
        raise HTTPException(status_code=400, detail="Empty URL")

    try:
        platform_data = detect_platform_data(raw_url)
    except PlatformDetectorError as exc:
        message = str(exc)
        if message == "Unsupported platform":
            raise HTTPException(status_code=400, detail="Unsupported platform") from exc
        if message in {"Invalid URL", "Empty URL"}:
            raise HTTPException(status_code=400, detail=message) from exc
        raise HTTPException(status_code=400, detail=message) from exc

    demo_user = crud.create_demo_user_if_not_exists(db)
    try:
        account = crud.create_account(db, demo_user.id, platform_data)
    except crud.AccountAlreadyExistsError as exc:
        raise HTTPException(status_code=409, detail="Account already exists") from exc

    return account


@router.get("", response_model=list[schemas.SocialAccountRead])
def get_accounts(platform: str | None = Query(default=None), db: Session = Depends(get_db)):
    _validate_platform_filter(platform)
    demo_user = crud.create_demo_user_if_not_exists(db)
    return crud.list_accounts(db, demo_user.id, platform=platform)


@router.get("/{account_id}", response_model=schemas.SocialAccountRead)
def get_account(account_id: int, db: Session = Depends(get_db)):
    demo_user = crud.create_demo_user_if_not_exists(db)
    account = crud.get_account_by_id(db, account_id)
    if not account or account.user_id != demo_user.id:
        raise HTTPException(status_code=404, detail="Account not found")
    return account


@router.delete("/{account_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_account(account_id: int, db: Session = Depends(get_db)):
    demo_user = crud.create_demo_user_if_not_exists(db)
    deleted = crud.delete_account(db, demo_user.id, account_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Account not found")
    return None


@router.get("/{account_id}/metrics", response_model=list[schemas.MetricSnapshotRead])
def get_account_metrics(account_id: int, db: Session = Depends(get_db)):
    demo_user = crud.create_demo_user_if_not_exists(db)
    metrics = crud.get_account_metrics(db, demo_user.id, account_id)
    if metrics is None:
        raise HTTPException(status_code=404, detail="Account not found")
    return metrics
