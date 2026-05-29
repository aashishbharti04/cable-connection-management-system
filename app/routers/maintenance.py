"""Maintenance record routes."""

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse
from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import ensure_csrf_token, require_user, verify_csrf
from app.models import User
from app.schemas import MaintenanceCreate
from app.services import maintenance as service
from app.services.exceptions import DuplicateError, NotFoundError
from app.web import flash, render

router = APIRouter(prefix="/maintenance", tags=["maintenance"])


@router.get("")
def list_records(
    request: Request,
    q: str | None = None,
    user: User = Depends(require_user),
    db: Session = Depends(get_db),
    _: str = Depends(ensure_csrf_token),
):
    records = service.list_records(db, q)
    template = (
        "maintenance/_table.html" if request.headers.get("HX-Request") else "maintenance/index.html"
    )
    return render(request, template, {"title": "Maintenance", "records": records, "q": q or ""})


@router.post("")
def create_record(
    request: Request,
    code: str = Form(...),
    name: str = Form(...),
    fees: str = Form(...),
    rating: str = Form(...),
    user: User = Depends(require_user),
    db: Session = Depends(get_db),
    _: None = Depends(verify_csrf),
):
    form = {"code": code, "name": name, "fees": fees, "rating": rating}
    try:
        data = MaintenanceCreate(**form)
        service.create_record(db, data)
    except ValidationError as exc:
        msg = exc.errors()[0]["msg"].replace("Value error, ", "")
        return render(
            request,
            "maintenance/index.html",
            {
                "title": "Maintenance",
                "records": service.list_records(db),
                "error": msg,
                "form": form,
            },
            status_code=400,
        )
    except DuplicateError as exc:
        return render(
            request,
            "maintenance/index.html",
            {
                "title": "Maintenance",
                "records": service.list_records(db),
                "error": str(exc),
                "form": form,
            },
            status_code=409,
        )
    flash(request, f"Maintenance record “{data.name}” added.")
    return RedirectResponse("/maintenance", status_code=303)


@router.post("/{record_id}/delete")
def delete_record(
    request: Request,
    record_id: int,
    user: User = Depends(require_user),
    db: Session = Depends(get_db),
    _: None = Depends(verify_csrf),
):
    try:
        service.delete_record(db, record_id)
        flash(request, "Maintenance record deleted.", "info")
    except NotFoundError as exc:
        flash(request, str(exc), "error")
    return RedirectResponse("/maintenance", status_code=303)
