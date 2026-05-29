"""Customer service."""

from sqlalchemy import String, cast, func, or_, select
from sqlalchemy.orm import Session

from app.models import Customer
from app.schemas import CustomerCreate
from app.services.exceptions import DuplicateError, NotFoundError


def list_customers(db: Session, query: str | None = None) -> list[Customer]:
    """Return all customers, optionally filtered by a search ``query``."""
    stmt = select(Customer).order_by(Customer.created_at.desc())
    if query:
        like = f"%{query.strip()}%"
        stmt = stmt.where(
            or_(
                Customer.name.ilike(like),
                Customer.address.ilike(like),
                Customer.phone.ilike(like),
                cast(Customer.code, String).ilike(like),
            )
        )
    return list(db.scalars(stmt).all())


def get_customer(db: Session, customer_id: int) -> Customer:
    customer = db.get(Customer, customer_id)
    if customer is None:
        raise NotFoundError("Customer not found.")
    return customer


def create_customer(db: Session, data: CustomerCreate) -> Customer:
    """Create a customer, rejecting a duplicate ``code``."""
    if db.scalar(select(Customer).where(Customer.code == data.code)):
        raise DuplicateError(f"A customer with code {data.code} already exists.")
    customer = Customer(**data.model_dump())
    db.add(customer)
    db.commit()
    db.refresh(customer)
    return customer


def delete_customer(db: Session, customer_id: int) -> None:
    db.delete(get_customer(db, customer_id))
    db.commit()


def count_customers(db: Session) -> int:
    return db.scalar(select(func.count()).select_from(Customer)) or 0
