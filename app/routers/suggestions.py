"""Suggestion routes."""

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse
from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import ensure_csrf_token, require_user, verify_csrf
from app.models import User
from app.schemas import SuggestionCreate
from app.services import suggestion as service
from app.services.exceptions import DuplicateError, NotFoundError
from app.web import flash, render

router = APIRouter(prefix="/suggestions", tags=["suggestions"])


@router.get("")
def list_suggestions(
    request: Request,
    q: str | None = None,
    user: User = Depends(require_user),
    db: Session = Depends(get_db),
    _: str = Depends(ensure_csrf_token),
):
    suggestions = service.list_suggestions(db, q)
    template = (
        "suggestions/_table.html" if request.headers.get("HX-Request") else "suggestions/index.html"
    )
    return render(
        request, template, {"title": "Suggestions", "suggestions": suggestions, "q": q or ""}
    )


@router.post("")
def create_suggestion(
    request: Request,
    code: str = Form(...),
    name: str = Form(...),
    message: str = Form(...),
    user: User = Depends(require_user),
    db: Session = Depends(get_db),
    _: None = Depends(verify_csrf),
):
    form = {"code": code, "name": name, "message": message}
    try:
        data = SuggestionCreate(**form)
        service.create_suggestion(db, data)
    except ValidationError as exc:
        msg = exc.errors()[0]["msg"].replace("Value error, ", "")
        return render(
            request,
            "suggestions/index.html",
            {
                "title": "Suggestions",
                "suggestions": service.list_suggestions(db),
                "error": msg,
                "form": form,
            },
            status_code=400,
        )
    except DuplicateError as exc:
        return render(
            request,
            "suggestions/index.html",
            {
                "title": "Suggestions",
                "suggestions": service.list_suggestions(db),
                "error": str(exc),
                "form": form,
            },
            status_code=409,
        )
    flash(request, "Suggestion recorded. Thank you!")
    return RedirectResponse("/suggestions", status_code=303)


@router.post("/{suggestion_id}/delete")
def delete_suggestion(
    request: Request,
    suggestion_id: int,
    user: User = Depends(require_user),
    db: Session = Depends(get_db),
    _: None = Depends(verify_csrf),
):
    try:
        service.delete_suggestion(db, suggestion_id)
        flash(request, "Suggestion deleted.", "info")
    except NotFoundError as exc:
        flash(request, str(exc), "error")
    return RedirectResponse("/suggestions", status_code=303)
