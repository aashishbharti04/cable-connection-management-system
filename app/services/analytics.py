"""Aggregated statistics for the dashboard.

This is brand-new functionality (the original scripts had no reporting). It is
read-only and computed with grouped SQL aggregates rather than Python loops.
"""

from dataclasses import dataclass, field

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Customer, MaintenanceRecord, Suggestion


@dataclass
class DashboardStats:
    """Everything the dashboard template needs in one object."""

    customer_count: int = 0
    maintenance_count: int = 0
    suggestion_count: int = 0
    average_rating: float = 0.0
    total_fees: int = 0
    customers_by_year: list[tuple[int, int]] = field(default_factory=list)
    rating_buckets: list[tuple[str, int]] = field(default_factory=list)
    recent_customers: list[Customer] = field(default_factory=list)
    recent_suggestions: list[Suggestion] = field(default_factory=list)


def get_dashboard_stats(db: Session) -> DashboardStats:
    """Compute all dashboard metrics in a handful of queries."""
    stats = DashboardStats()

    stats.customer_count = db.scalar(select(func.count()).select_from(Customer)) or 0
    stats.maintenance_count = db.scalar(select(func.count()).select_from(MaintenanceRecord)) or 0
    stats.suggestion_count = db.scalar(select(func.count()).select_from(Suggestion)) or 0
    stats.average_rating = round(db.scalar(select(func.avg(MaintenanceRecord.rating))) or 0.0, 1)
    stats.total_fees = int(db.scalar(select(func.sum(MaintenanceRecord.fees))) or 0)

    # Customers grouped by the year they joined (ascending).
    stats.customers_by_year = [
        (int(year), int(count))
        for year, count in db.execute(
            select(Customer.start_year, func.count())
            .group_by(Customer.start_year)
            .order_by(Customer.start_year)
        ).all()
    ]

    # Rating distribution bucketed into bands.
    bands = [("0–2", 0, 2), ("2–4", 2, 4), ("4–6", 4, 6), ("6–8", 6, 8), ("8–10", 8, 10.01)]
    buckets: list[tuple[str, int]] = []
    for label, low, high in bands:
        count = (
            db.scalar(
                select(func.count())
                .select_from(MaintenanceRecord)
                .where(MaintenanceRecord.rating >= low, MaintenanceRecord.rating < high)
            )
            or 0
        )
        buckets.append((label, count))
    stats.rating_buckets = buckets

    stats.recent_customers = list(
        db.scalars(select(Customer).order_by(Customer.created_at.desc()).limit(5)).all()
    )
    stats.recent_suggestions = list(
        db.scalars(select(Suggestion).order_by(Suggestion.created_at.desc()).limit(5)).all()
    )
    return stats
