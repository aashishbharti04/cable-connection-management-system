"""Suggestion service."""

from sqlalchemy import String, cast, func, or_, select
from sqlalchemy.orm import Session

from app.models import Suggestion
from app.schemas import SuggestionCreate
from app.services.exceptions import DuplicateError, NotFoundError


def list_suggestions(db: Session, query: str | None = None) -> list[Suggestion]:
    """Return all suggestions, optionally filtered by ``query``."""
    stmt = select(Suggestion).order_by(Suggestion.created_at.desc())
    if query:
        like = f"%{query.strip()}%"
        stmt = stmt.where(
            or_(
                Suggestion.name.ilike(like),
                Suggestion.message.ilike(like),
                cast(Suggestion.code, String).ilike(like),
            )
        )
    return list(db.scalars(stmt).all())


def get_suggestion(db: Session, suggestion_id: int) -> Suggestion:
    suggestion = db.get(Suggestion, suggestion_id)
    if suggestion is None:
        raise NotFoundError("Suggestion not found.")
    return suggestion


def create_suggestion(db: Session, data: SuggestionCreate) -> Suggestion:
    if db.scalar(select(Suggestion).where(Suggestion.code == data.code)):
        raise DuplicateError(f"A suggestion with code {data.code} already exists.")
    suggestion = Suggestion(**data.model_dump())
    db.add(suggestion)
    db.commit()
    db.refresh(suggestion)
    return suggestion


def delete_suggestion(db: Session, suggestion_id: int) -> None:
    db.delete(get_suggestion(db, suggestion_id))
    db.commit()


def count_suggestions(db: Session) -> int:
    return db.scalar(select(func.count()).select_from(Suggestion)) or 0
