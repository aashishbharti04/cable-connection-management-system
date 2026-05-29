"""Customer management routes."""

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse
from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import ensure_csrf_token, require_user, verify_csrf
from app.models import User
from app.schemas import CustomerCreate
from app.services import customer as service
from app.services.exceptions import DuplicateError, NotFoundError
from app.web import flash, render

router = APIRouter(prefix="/customers", tags=["customers"])


@router.get("")
def list_customers(
    request: Request,
    q: str | None = None,
    user: User = Depends(require_user),
    db: Session = Depends(get_db),
    _: str = Depends(ensure_csrf_token),
):
    customers = service.list_customers(db, q)
    template = (
        "customers/_table.html" if request.headers.get("HX-Request") else "customers/index.html"
    )
    return render(request, template, {"title": "Customers", "customers": customers, "q": q or ""})


@router.post("")
def create_customer(
    request: Request,
    code: str = Form(...),
    name: str = Form(...),
    phone: str = Form(...),
    start_year: str = Form(...),
    address: str = Form(...),
    user: User = Depends(require_user),
    db: Session = Depends(get_db),
    _: None = Depends(verify_csrf),
):
    form = {
        "code": code,
        "name": name,
        "phone": phone,
        "start_year": start_year,
        "address": address,
    }
    try:
        data = CustomerCreate(**form)
        service.create_customer(db, data)
    except ValidationError as exc:
        msg = exc.errors()[0]["msg"].replace("Value error, ", "")
        return render(
            request,
            "customers/index.html",
            {
                "title": "Customers",
                "customers": service.list_customers(db),
                "error": msg,
                "form": form,
            },
            status_code=400,
        )
    except DuplicateError as exc:
        return render(
            request,
            "customers/index.html",
            {
                "title": "Customers",
                "customers": service.list_customers(db),
                "error": str(exc),
                "form": form,
            },
            status_code=409,
        )
    flash(request, f"Customer “{data.name}” added.")
    return RedirectResponse("/customers", status_code=303)


@router.post("/{customer_id}/delete")
def delete_customer(
    request: Request,
    customer_id: int,
    user: User = Depends(require_user),
    db: Session = Depends(get_db),
    _: None = Depends(verify_csrf),
):
    try:
        service.delete_customer(db, customer_id)
        flash(request, "Customer deleted.", "info")
    except NotFoundError as exc:
        flash(request, str(exc), "error")
    return RedirectResponse("/customers", status_code=303)
