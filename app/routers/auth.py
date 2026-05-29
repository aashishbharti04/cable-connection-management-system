"""Authentication routes: register, login, logout and account deletion."""

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse
from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import (
    ensure_csrf_token,
    get_current_user,
    login_user,
    logout_user,
    verify_csrf,
)
from app.models import User
from app.schemas import Credentials, SignUp
from app.services import auth as auth_service
from app.services.exceptions import AuthError
from app.web import flash, render

router = APIRouter(tags=["auth"])


def _first_error(exc: ValidationError) -> str:
    """Return the first human-readable message from a validation error."""
    return exc.errors()[0]["msg"].replace("Value error, ", "")


@router.get("/login")
def login_form(
    request: Request,
    user: User | None = Depends(get_current_user),
    _: str = Depends(ensure_csrf_token),
):
    if user:
        return RedirectResponse("/dashboard", status_code=303)
    return render(request, "auth/login.html", {"title": "Sign in"})


@router.post("/login")
def login_submit(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db),
    _: None = Depends(verify_csrf),
):
    try:
        creds = Credentials(username=username, password=password)
        user = auth_service.authenticate(db, creds.username, creds.password)
    except (ValidationError, AuthError) as exc:
        message = _first_error(exc) if isinstance(exc, ValidationError) else str(exc)
        return render(
            request,
            "auth/login.html",
            {"title": "Sign in", "error": message, "username": username},
            status_code=401,
        )
    login_user(request, user)
    flash(request, f"Welcome back, {user.username}!")
    return RedirectResponse("/dashboard", status_code=303)


@router.get("/register")
def register_form(request: Request, _: str = Depends(ensure_csrf_token)):
    return render(request, "auth/register.html", {"title": "Create account"})


@router.post("/register")
def register_submit(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    confirm_password: str = Form(...),
    db: Session = Depends(get_db),
    _: None = Depends(verify_csrf),
):
    try:
        data = SignUp(username=username, password=password, confirm_password=confirm_password)
        user = auth_service.register(db, data.username, data.password)
    except (ValidationError, AuthError) as exc:
        message = _first_error(exc) if isinstance(exc, ValidationError) else str(exc)
        return render(
            request,
            "auth/register.html",
            {"title": "Create account", "error": message, "username": username},
            status_code=400,
        )
    login_user(request, user)
    flash(request, "Your account is ready. Welcome aboard!")
    return RedirectResponse("/dashboard", status_code=303)


@router.post("/logout")
def logout(request: Request, _: None = Depends(verify_csrf)):
    logout_user(request)
    flash(request, "You have been signed out.", "info")
    return RedirectResponse("/", status_code=303)


@router.get("/account/delete")
def delete_account_form(
    request: Request,
    user: User | None = Depends(get_current_user),
    _: str = Depends(ensure_csrf_token),
):
    if not user:
        return RedirectResponse("/login", status_code=303)
    return render(request, "auth/delete_account.html", {"title": "Delete account"})


@router.post("/account/delete")
def delete_account_submit(
    request: Request,
    password: str = Form(...),
    db: Session = Depends(get_db),
    _: None = Depends(verify_csrf),
):
    username = request.session.get("username")
    if not username:
        return RedirectResponse("/login", status_code=303)
    try:
        auth_service.delete_account(db, username, password)
    except AuthError as exc:
        return render(
            request,
            "auth/delete_account.html",
            {"title": "Delete account", "error": str(exc)},
            status_code=400,
        )
    logout_user(request)
    flash(request, "Your account has been permanently deleted.", "info")
    return RedirectResponse("/", status_code=303)
