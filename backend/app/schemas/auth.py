import re
from typing import Any


EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PASSWORD_MIN_LENGTH = 12
PASSWORD_MAX_LENGTH = 128


class InputError(ValueError):
    def __init__(self, message: str, fields: dict[str, str] | None = None) -> None:
        super().__init__(message)
        self.fields = fields or {}


def _object_payload(payload: Any) -> dict[str, Any]:
    if not isinstance(payload, dict):
        raise InputError("O corpo da requisição deve ser um objeto JSON.")
    return payload


def normalize_email(value: Any) -> str:
    if not isinstance(value, str):
        raise InputError("Informe um email válido.", {"email": "Email inválido."})
    email = value.strip().casefold()
    if len(email) > 320 or not EMAIL_PATTERN.fullmatch(email):
        raise InputError("Informe um email válido.", {"email": "Email inválido."})
    return email


def validate_password(value: Any) -> str:
    if not isinstance(value, str) or not PASSWORD_MIN_LENGTH <= len(value) <= PASSWORD_MAX_LENGTH:
        raise InputError(
            f"A senha deve ter entre {PASSWORD_MIN_LENGTH} e {PASSWORD_MAX_LENGTH} caracteres.",
            {"password": f"Use entre {PASSWORD_MIN_LENGTH} e {PASSWORD_MAX_LENGTH} caracteres."},
        )
    return value


def parse_registration(payload: Any) -> tuple[str, str, str]:
    data = _object_payload(payload)
    name = data.get("name")
    if not isinstance(name, str) or not 1 <= len(name.strip()) <= 120:
        raise InputError("Informe seu nome (até 120 caracteres).", {"name": "Nome inválido."})
    email = normalize_email(data.get("email"))
    password = validate_password(data.get("password"))
    return name.strip(), email, password


def parse_login(payload: Any) -> tuple[str, str]:
    data = _object_payload(payload)
    email = normalize_email(data.get("email"))
    password = data.get("password")
    if not isinstance(password, str) or not password:
        raise InputError("Email ou senha inválidos.")
    return email, password


def parse_email_request(payload: Any) -> str:
    data = _object_payload(payload)
    return normalize_email(data.get("email"))


def parse_password_reset(payload: Any) -> tuple[str, str]:
    data = _object_payload(payload)
    token = data.get("token")
    if not isinstance(token, str) or not 20 <= len(token) <= 256:
        raise InputError("Link de recuperação inválido ou expirado.", {"token": "Token inválido."})
    password = validate_password(data.get("password"))
    return token, password
