"""Jinja2 template configuration, flash messages and shared render helpers."""

from datetime import datetime
from pathlib import Path
from typing import Any

from fastapi import Request
from fastapi.templating import Jinja2Templates

from app.config import settings
from app.constants import CONTACT_EMAIL, OPEN_SOURCE_NOTICE, SOCIAL_LINKS

_TEMPLATES_DIR = Path(__file__).parent / "templates"

templates = Jinja2Templates(directory=str(_TEMPLATES_DIR))

# Values available to every template without being passed explicitly.
templates.env.globals.update(
    app_name=settings.app_name,
    contact_email=CONTACT_EMAIL,
    social_links=SOCIAL_LINKS,
    open_source_notice=OPEN_SOURCE_NOTICE,
)


def current_year() -> int:
    return datetime.now().year


templates.env.globals["current_year"] = current_year


# --------------------------------------------------------------------------- #
# Flash messages (one-shot notifications stored in the session)
# --------------------------------------------------------------------------- #
def flash(request: Request, message: str, category: str = "success") -> None:
    """Queue a flash message to show on the next rendered page."""
    request.session.setdefault("_flashes", []).append({"message": message, "category": category})


def get_flashes(request: Request) -> list[dict[str, str]]:
    """Pop and return queued flash messages."""
    return request.session.pop("_flashes", [])


def render(
    request: Request,
    template: str,
    context: dict[str, Any] | None = None,
    status_code: int = 200,
):
    """Render ``template`` with the shared context (flashes, user, csrf) merged in."""
    payload: dict[str, Any] = {
        "request": request,
        "flashes": get_flashes(request),
        "current_user": request.session.get("username"),
        "csrf_token": request.session.get("csrf_token"),
        "is_htmx": request.headers.get("HX-Request") == "true",
    }
    if context:
        payload.update(context)
    return templates.TemplateResponse(
        request=request, name=template, context=payload, status_code=status_code
    )
