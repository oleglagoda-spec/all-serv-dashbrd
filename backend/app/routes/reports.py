import csv
import io
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from sqlalchemy.orm import Session

from app import crud
from app.database import get_db

router = APIRouter(tags=["reports"])
VALID_PLATFORMS = {"youtube", "tiktok", "instagram"}
VALID_FORMATS = {"csv", "pdf"}


def _validate_platform(platform: str | None):
    if platform and platform not in VALID_PLATFORMS:
        raise HTTPException(status_code=400, detail="Invalid platform filter")


def _validate_format(fmt: str):
    if fmt not in VALID_FORMATS:
        raise HTTPException(status_code=400, detail="Unsupported export format")


@router.get("/export")
def export_report(
    format: str = Query(default="csv"),
    days: int = Query(default=7, ge=1, le=365),
    platform: str | None = Query(default=None),
    account_ids: list[int] | None = Query(default=None),
    db: Session = Depends(get_db),
):
    _validate_platform(platform)
    _validate_format(format)

    demo_user = crud.create_demo_user_if_not_exists(db)
    rows = crud.get_report_rows(
        db,
        demo_user.id,
        days=days,
        platform=platform,
        account_ids=account_ids,
    )

    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")

    if format == "csv":
        output = io.StringIO()
        writer = csv.DictWriter(
            output,
            fieldnames=[
                "date",
                "platform",
                "account_id",
                "username",
                "display_name",
                "daily_followers",
                "daily_views",
                "daily_likes",
                "daily_comments",
                "daily_shares",
                "daily_saves",
            ],
        )
        writer.writeheader()
        writer.writerows(rows)
        output.seek(0)

        return StreamingResponse(
            iter([output.getvalue()]),
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename=report_{timestamp}.csv"},
        )

    pdf_buffer = io.BytesIO()
    pdf = canvas.Canvas(pdf_buffer, pagesize=A4)
    width, height = A4

    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(40, height - 40, f"Social Metrics Report | days={days} | platform={platform or 'all'}")
    pdf.setFont("Helvetica", 9)

    y = height - 70
    for row in rows:
        line = (
            f"{row['date']} | {row['platform']} | @{row['username']} | "
            f"views:{row['daily_views']} likes:{row['daily_likes']} comments:{row['daily_comments']}"
        )
        pdf.drawString(40, y, line[:140])
        y -= 14
        if y < 40:
            pdf.showPage()
            pdf.setFont("Helvetica", 9)
            y = height - 40

    pdf.save()
    pdf_buffer.seek(0)

    return StreamingResponse(
        pdf_buffer,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=report_{timestamp}.pdf"},
    )