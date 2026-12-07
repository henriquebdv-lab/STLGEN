from datetime import datetime, timedelta, timezone
import hashlib
import secrets
import uuid
from typing import Any

import jwt
from flask import current_app, request
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import AuthSession, PasswordReset, User
from app.models.user import utc_now
from app.schemas.auth import InputError


class AuthenticationError(Exception):
    def __init__(self, code: str, message: str, status_code: int = 401) -> None:
        super().__init__(message)
        self.code = code
        self.status_code = status_code


def _password_reset_hash(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def _aware_utc(value: datetime) -> datetime:
    return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value.astimezone(timezone.utc)


def create_user(session: Session, name: str, email: str, password: str) -> User:
    if session.scalar(select(User.id).where(User.email == email)) is not None:
        raise AuthenticationError("email_already_registered", "Este email já possui uma conta.", 409)

    user = User(name=name, email=email, password_hash="")
    user.set_password(password)
    session.add(user)
    try:
        session.flush()
    except IntegrityError as error:
        session.rollback()
        raise AuthenticationError(
            "email_already_registered", "Este email já possui uma conta.", 409
        ) from error
    return user


def authenticate_user(session: Session, email: str, password: str) -> User:
    user = session.scalar(select(User).where(User.email == email))
    if user is None or not user.is_active or not user.check_password(password):
        raise AuthenticationError("invalid_credentials", "Email ou senha inválidos.")
    return user


def issue_access_token(session: Session, user: User) -> tuple[str, datetime]:
    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(hours=current_app.config["JWT_ACCESS_TOKEN_HOURS"])
    jti = str(uuid.uuid4())
    token = jwt.encode(
        {
            "sub": str(user.id),
            "jti": jti,
            "iat": now,
            "exp": expires_at,
            "iss": current_app.config["JWT_ISSUER"],
            "type": "access",
        },
        current_app.config["JWT_SECRET"],
        algorithm="HS256",
    )
    session.add(AuthSession(jti=jti, user_id=user.id, expires_at=expires_at))
    session.commit()
    return token, expires_at


def get_current_user(session: Session, token: str | None = None) -> User:
    access_token = token or request.cookies.get(current_app.config["COOKIE_NAME"])
    if not access_token:
        raise AuthenticationError("authentication_required", "Autenticação necessária.")

    try:
        claims = jwt.decode(
            access_token,
            current_app.config["JWT_SECRET"],
            algorithms=["HS256"],
            issuer=current_app.config["JWT_ISSUER"],
            options={"require": ["sub", "jti", "iat", "exp", "iss", "type"]},
        )
        if claims["type"] != "access":
            raise jwt.InvalidTokenError("Unexpected token type")
        user_id = int(claims["sub"])
        jti = str(claims["jti"])
    except (jwt.PyJWTError, ValueError, TypeError) as error:
        raise AuthenticationError("invalid_token", "Sessão inválida ou expirada.") from error

    auth_session = session.get(AuthSession, jti)
    if (
        auth_session is None
        or auth_session.user_id != user_id
        or auth_session.revoked_at is not None
        or _aware_utc(auth_session.expires_at) <= datetime.now(timezone.utc)
    ):
        raise AuthenticationError("invalid_token", "Sessão inválida ou expirada.")

    user = session.get(User, user_id)
    if user is None or not user.is_active:
        raise AuthenticationError("invalid_token", "Sessão inválida ou expirada.")
    return user


def revoke_access_token(session: Session, token: str | None = None) -> None:
    access_token = token or request.cookies.get(current_app.config["COOKIE_NAME"])
    if not access_token:
        return
    try:
        claims: dict[str, Any] = jwt.decode(
            access_token,
            current_app.config["JWT_SECRET"],
            algorithms=["HS256"],
            issuer=current_app.config["JWT_ISSUER"],
            options={"require": ["sub", "jti", "exp", "iss", "type"]},
        )
        if claims["type"] != "access":
            return
        auth_session = session.get(AuthSession, str(claims["jti"]))
        if auth_session is not None and auth_session.revoked_at is None:
            auth_session.revoked_at = utc_now()
            session.commit()
    except (jwt.PyJWTError, ValueError, TypeError):
        session.rollback()


def create_password_reset(session: Session, email: str) -> tuple[str, str] | None:
    user = session.scalar(select(User).where(User.email == email, User.is_active.is_(True)))
    if user is None:
        return None

    now = datetime.now(timezone.utc)
    session.execute(
        update(PasswordReset)
        .where(PasswordReset.user_id == user.id, PasswordReset.used_at.is_(None))
        .values(used_at=now)
    )
    token = secrets.token_urlsafe(32)
    expires_at = now + timedelta(minutes=current_app.config["RESET_TOKEN_MINUTES"])
    session.add(
        PasswordReset(
            token_hash=_password_reset_hash(token),
            user_id=user.id,
            expires_at=expires_at,
        )
    )
    session.commit()
    reset_url = f"{current_app.config['APP_PUBLIC_URL']}/reset-password?token={token}"
    return user.email, reset_url


def reset_password(session: Session, token: str, new_password: str) -> None:
    reset = session.get(PasswordReset, _password_reset_hash(token))
    if (
        reset is None
        or reset.used_at is not None
        or _aware_utc(reset.expires_at) <= datetime.now(timezone.utc)
    ):
        raise InputError("Link de recuperação inválido ou expirado.", {"token": "Token inválido ou expirado."})

    user = session.get(User, reset.user_id)
    if user is None or not user.is_active:
        raise InputError("Link de recuperação inválido ou expirado.", {"token": "Token inválido ou expirado."})

    now = datetime.now(timezone.utc)
    user.set_password(new_password)
    reset.used_at = now
    session.execute(
        update(AuthSession)
        .where(AuthSession.user_id == user.id, AuthSession.revoked_at.is_(None))
        .values(revoked_at=now)
    )
    session.commit()
