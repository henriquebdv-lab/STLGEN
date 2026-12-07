import logging
import smtplib
import ssl
from collections.abc import Callable
from datetime import datetime, timezone
from functools import wraps
from typing import Any, TypeVar, cast

from flask import Blueprint, Response, current_app, jsonify, request
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.db.database import get_session
from app.models import User
from app.schemas.auth import (
    InputError,
    parse_email_request,
    parse_login,
    parse_password_reset,
    parse_registration,
)
from app.services.auth.email import send_password_reset_email
from app.services.auth.service import (
    AuthenticationError,
    authenticate_user,
    create_password_reset,
    create_user,
    get_current_user,
    issue_access_token,
    reset_password,
    revoke_access_token,
)


auth_bp = Blueprint("auth", __name__)
logger = logging.getLogger(__name__)
F = TypeVar("F", bound=Callable[..., Any])


def _error(
    code: str,
    message: str,
    status_code: int,
    fields: dict[str, str] | None = None,
) -> tuple[Response, int]:
    body: dict[str, Any] = {"error": {"code": code, "message": message}}
    if fields:
        body["error"]["fields"] = fields
    return jsonify(body), status_code


def _json_body() -> Any:
    return request.get_json(silent=True)


def _authenticated(function: F) -> F:
    @wraps(function)
    def wrapper(*args: Any, **kwargs: Any):
        session = cast(Session, get_session())
        try:
            user = get_current_user(session)
        except AuthenticationError as error:
            return _error(error.code, str(error), error.status_code)
        return function(user, *args, **kwargs)

    return cast(F, wrapper)


def _set_access_cookie(response: Response, token: str, expires_at: datetime) -> None:
    max_age = max(0, int((expires_at - datetime.now(timezone.utc)).total_seconds()))
    response.set_cookie(
        current_app.config["COOKIE_NAME"],
        token,
        max_age=max_age,
        expires=expires_at,
        httponly=True,
        secure=current_app.config["COOKIE_SECURE"],
        samesite=current_app.config["COOKIE_SAMESITE"],
        path=current_app.config["COOKIE_PATH"],
    )


def _clear_access_cookie(response: Response) -> None:
    response.delete_cookie(
        current_app.config["COOKIE_NAME"],
        path=current_app.config["COOKIE_PATH"],
        secure=current_app.config["COOKIE_SECURE"],
        httponly=True,
        samesite=current_app.config["COOKIE_SAMESITE"],
    )


@auth_bp.post("/register")
def register():
    session = cast(Session, get_session())
    try:
        name, email, password = parse_registration(_json_body())
        user = create_user(session, name, email, password)
        token, expires_at = issue_access_token(session, user)
    except InputError as error:
        return _error("validation_error", str(error), 400, error.fields)
    except AuthenticationError as error:
        return _error(error.code, str(error), error.status_code)
    except SQLAlchemyError:
        session.rollback()
        logger.exception("Account registration failed")
        return _error("registration_failed", "Não foi possível concluir o cadastro.", 500)

    response = jsonify(user=user.public_data())
    response.status_code = 201
    _set_access_cookie(response, token, expires_at)
    return response


@auth_bp.post("/login")
def login():
    session = cast(Session, get_session())
    try:
        email, password = parse_login(_json_body())
        user = authenticate_user(session, email, password)
        token, expires_at = issue_access_token(session, user)
    except InputError as error:
        return _error("validation_error", str(error), 400, error.fields)
    except AuthenticationError as error:
        return _error(error.code, str(error), error.status_code)
    except SQLAlchemyError:
        session.rollback()
        logger.exception("Login failed due to a database error")
        return _error("login_failed", "Não foi possível iniciar a sessão.", 500)

    response = jsonify(user=user.public_data())
    _set_access_cookie(response, token, expires_at)
    return response


@auth_bp.post("/logout")
def logout():
    session = cast(Session, get_session())
    try:
        revoke_access_token(session)
    except SQLAlchemyError:
        session.rollback()
        logger.exception("Logout failed due to a database error")
        return _error("logout_failed", "Não foi possível encerrar a sessão.", 500)
    response = jsonify(message="Sessão encerrada.")
    _clear_access_cookie(response)
    return response


@auth_bp.get("/me")
@_authenticated
def me(user: User):
    return jsonify(user=user.public_data())


@auth_bp.post("/forgot-password")
def forgot_password():
    session = cast(Session, get_session())
    try:
        email = parse_email_request(_json_body())
    except InputError as error:
        return _error("validation_error", str(error), 400, error.fields)

    if not current_app.config["SMTP_HOST"] or not current_app.config["SMTP_FROM"]:
        return _error(
            "recovery_unavailable",
            "A recuperação de senha está temporariamente indisponível.",
            503,
        )

    try:
        recovery = create_password_reset(session, email)
    except SQLAlchemyError:
        session.rollback()
        logger.exception("Password recovery request could not be recorded")
        return _error("recovery_unavailable", "A recuperação de senha está temporariamente indisponível.", 503)

    if recovery is not None:
        recipient, reset_url = recovery
        try:
            send_password_reset_email(current_app.config, recipient, reset_url)
        except (OSError, RuntimeError, smtplib.SMTPException, ssl.SSLError):
            # A resposta é idêntica para contas existentes e inexistentes para
            # não revelar a existência de uma conta pelo endpoint público.
            logger.exception("Password recovery email delivery failed")

    return jsonify(
        message="Se a conta existir, enviaremos instruções para redefinir a senha."
    ), 202


@auth_bp.post("/reset-password")
def reset_password_route():
    session = cast(Session, get_session())
    try:
        token, password = parse_password_reset(_json_body())
        reset_password(session, token, password)
    except InputError as error:
        session.rollback()
        return _error("validation_error", str(error), 400, error.fields)
    except SQLAlchemyError:
        session.rollback()
        logger.exception("Password reset failed due to a database error")
        return _error("reset_failed", "Não foi possível redefinir a senha.", 500)
    return jsonify(message="Senha redefinida. Entre novamente com a nova senha.")
