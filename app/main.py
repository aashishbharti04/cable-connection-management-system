"""Application factory and global wiring.

Run locally with:  ``uvicorn app.main:app --reload``
"""

from collections.abc import Awaitable, Callable
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request, Response
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.middleware.sessions import SessionMiddleware

from app import __version__
from app.config import settings
from app.database import init_db
from app.routers import api, auth, customers, dashboard, maintenance, suggestions
from app.web import render

_STATIC_DIR = Path(__file__).parent / "static"

# Content-Security-Policy. The Tailwind CDN and htmx (unpkg) plus Google Fonts
# are explicitly allowlisted; everything else falls back to 'self'.
_CSP = "; ".join(
    [
        "default-src 'self'",
        "img-src 'self' data:",
        "style-src 'self' 'unsafe-inline' https://cdn.tailwindcss.com https://fonts.googleapis.com",
        "font-src 'self' https://fonts.gstatic.com",
        "script-src 'self' 'unsafe-inline' https://cdn.tailwindcss.com https://unpkg.com",
        "connect-src 'self'",
    ]
)


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Create database tables on startup (idempotent)."""
    init_db()
    yield


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.app_name,
        version=__version__,
        description="A modern cable connection management system.",
        lifespan=lifespan,
        docs_url="/docs",
        redoc_url="/redoc",
    )

    # Signed, HTTP-only session cookies (replaces the original's lack of sessions).
    app.add_middleware(
        SessionMiddleware,
        secret_key=settings.secret_key,
        https_only=settings.session_https_only,
        max_age=settings.session_max_age,
        same_site="lax",
    )

    app.mount("/static", StaticFiles(directory=str(_STATIC_DIR)), name="static")

    for module in (dashboard, auth, customers, maintenance, suggestions, api):
        app.include_router(module.router)

    _register_security_headers(app)
    _register_error_handlers(app)
    return app


def _register_security_headers(app: FastAPI) -> None:
    """Add baseline hardening headers to every response."""

    @app.middleware("http")
    async def security_headers(
        request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        response = await call_next(request)
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.headers.setdefault("Content-Security-Policy", _CSP)
        return response


def _register_error_handlers(app: FastAPI) -> None:
    """Render friendly HTML error pages and honour redirect-as-exception."""

    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(request: Request, exc: StarletteHTTPException):
        location = (exc.headers or {}).get("Location")
        if location:  # e.g. require_user redirecting an anonymous visitor to /login
            return RedirectResponse(location, status_code=exc.status_code)
        if exc.status_code == 404:
            return render(request, "errors/404.html", {"title": "Not found"}, status_code=404)
        if exc.status_code == 403:
            return render(request, "errors/403.html", {"title": "Forbidden"}, status_code=403)
        return render(
            request,
            "errors/generic.html",
            {"title": "Error", "status_code": exc.status_code, "detail": exc.detail},
            status_code=exc.status_code,
        )

    if not settings.debug:
        # In production, swallow unexpected errors behind a styled 500 page.
        @app.exception_handler(Exception)
        async def unhandled_exception_handler(request: Request, exc: Exception):
            return render(request, "errors/500.html", {"title": "Server error"}, status_code=500)


app = create_app()
