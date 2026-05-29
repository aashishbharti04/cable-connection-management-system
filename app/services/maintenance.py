"""Maintenance record service."""

from sqlalchemy import String, cast, func, or_, select
from sqlalchemy.orm import Session

from app.models import MaintenanceRecord
from app.schemas import MaintenanceCreate
from app.services.exceptions import DuplicateError, NotFoundError


def list_records(db: Session, query: str | None = None) -> list[MaintenanceRecord]:
    """Return all maintenance records, optionally filtered by ``query``."""
    stmt = select(MaintenanceRecord).order_by(MaintenanceRecord.created_at.desc())
    if query:
        like = f"%{query.strip()}%"
        stmt = stmt.where(
            or_(
                MaintenanceRecord.name.ilike(like),
                cast(MaintenanceRecord.code, String).ilike(like),
            )
        )
    return list(db.scalars(stmt).all())


def get_record(db: Session, record_id: int) -> MaintenanceRecord:
    record = db.get(MaintenanceRecord, record_id)
    if record is None:
        raise NotFoundError("Maintenance record not found.")
    return record


def create_record(db: Session, data: MaintenanceCreate) -> MaintenanceRecord:
    if db.scalar(select(MaintenanceRecord).where(MaintenanceRecord.code == data.code)):
        raise DuplicateError(f"A maintenance record with code {data.code} already exists.")
    record = MaintenanceRecord(**data.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def delete_record(db: Session, record_id: int) -> None:
    db.delete(get_record(db, record_id))
    db.commit()


def count_records(db: Session) -> int:
    return db.scalar(select(func.count()).select_from(MaintenanceRecord)) or 0


def average_rating(db: Session) -> float:
    return round(db.scalar(select(func.avg(MaintenanceRecord.rating))) or 0.0, 1)


def total_fees(db: Session) -> int:
    return int(db.scalar(select(func.sum(MaintenanceRecord.fees))) or 0)
