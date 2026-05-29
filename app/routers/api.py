"""Read-only JSON API.

These endpoints are documented automatically at ``/docs`` (Swagger UI) and
``/redoc``. They share the same session authentication as the web UI.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app import __version__
from app.database import get_db
from app.dependencies import require_user
from app.models import User
from app.schemas import CustomerOut, MaintenanceOut, SuggestionOut
from app.services import analytics
from app.services import customer as customer_service
from app.services import maintenance as maintenance_service
from app.services import suggestion as suggestion_service

router = APIRouter(prefix="/api/v1", tags=["api"])


@router.get("/health", summary="Liveness probe")
def health() -> dict[str, str]:
    """Public health check used by load balancers and CI smoke tests."""
    return {"status": "ok", "version": __version__}


@router.get("/stats", summary="Aggregate counts and KPIs")
def stats(
    user: User = Depends(require_user), db: Session = Depends(get_db)
) -> dict[str, float | int]:
    s = analytics.get_dashboard_stats(db)
    return {
        "customers": s.customer_count,
        "maintenance_records": s.maintenance_count,
        "suggestions": s.suggestion_count,
        "average_rating": s.average_rating,
        "total_fees": s.total_fees,
    }


@router.get("/customers", response_model=list[CustomerOut], summary="List customers")
def customers(
    q: str | None = None,
    user: User = Depends(require_user),
    db: Session = Depends(get_db),
):
    return customer_service.list_customers(db, q)


@router.get("/maintenance", response_model=list[MaintenanceOut], summary="List maintenance records")
def maintenance(
    q: str | None = None,
    user: User = Depends(require_user),
    db: Session = Depends(get_db),
):
    return maintenance_service.list_records(db, q)


@router.get("/suggestions", response_model=list[SuggestionOut], summary="List suggestions")
def suggestions(
    q: str | None = None,
    user: User = Depends(require_user),
    db: Session = Depends(get_db),
):
    return suggestion_service.list_suggestions(db, q)
