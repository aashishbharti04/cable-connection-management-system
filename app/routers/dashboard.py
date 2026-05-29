"""Landing page and the authenticated analytics dashboard."""

from fastapi import APIRouter, Depends, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user, require_user
from app.models import User
from app.services import analytics
from app.web import render

router = APIRouter(tags=["dashboard"])


@router.get("/")
def landing(request: Request, user: User | None = Depends(get_current_user)):
    if user:
        return RedirectResponse("/dashboard", status_code=303)
    return render(request, "landing.html", {"title": "Home"})


@router.get("/dashboard")
def dashboard(
    request: Request,
    user: User = Depends(require_user),
    db: Session = Depends(get_db),
):
    stats = analytics.get_dashboard_stats(db)
    max_year_count = max((count for _, count in stats.customers_by_year), default=0)
    max_bucket_count = max((count for _, count in stats.rating_buckets), default=0)
    return render(
        request,
        "dashboard/index.html",
        {
            "title": "Dashboard",
            "stats": stats,
            "max_year_count": max_year_count,
            "max_bucket_count": max_bucket_count,
        },
    )
