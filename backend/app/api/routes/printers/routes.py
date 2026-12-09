import math

from flask import Blueprint, jsonify, request
from sqlalchemy.exc import SQLAlchemyError

from app.db.database import get_session
from app.models.printer import Printer
from app.services.auth.service import AuthenticationError, get_current_user


printers_bp = Blueprint("printers", __name__)


def _error(code: str, message: str, status_code: int, fields: dict[str, str] | None = None):
    body = {"error": {"code": code, "message": message}}
    if fields:
        body["error"]["fields"] = fields
    return jsonify(body), status_code


def _current_user():
    session = get_session()
    try:
        return get_current_user(session), None
    except AuthenticationError as error:
        return None, _error(error.code, str(error), error.status_code)
    except SQLAlchemyError:
        return None, _error("session_unavailable", "Não foi possível verificar a sessão.", 503)


def _payload():
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        raise ValueError("Envie um objeto JSON.")
    name = body.get("name")
    if not isinstance(name, str) or not name.strip():
        raise ValueError("O nome da impressora é obrigatório.")
    dimensions = {}
    fields = (("width_mm", "Largura"), ("depth_mm", "Profundidade"), ("height_mm", "Altura"))
    errors = {}
    for key, label in fields:
        value = body.get(key)
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            errors[key] = f"Informe a {label.lower()} em milímetros."
            continue
        number = float(value)
        if not math.isfinite(number) or number <= 0:
            errors[key] = f"A {label.lower()} deve ser maior que zero."
            continue
        dimensions[key] = number
    if errors:
        raise ValueError(("Dimensões inválidas.", errors))
    return name.strip()[:120], dimensions


def _ensure_default(session, user_id: int) -> None:
    printers = session.query(Printer).filter_by(user_id=user_id).all()
    if printers and not any(printer.is_default for printer in printers):
        printers[0].is_default = True


@printers_bp.get("")
def list_printers():
    user, auth_error = _current_user()
    if auth_error:
        return auth_error
    session = get_session()
    printers = session.query(Printer).filter_by(user_id=user.id).order_by(Printer.id.asc()).all()
    if not printers:
        printer = Printer(
            user_id=user.id,
            name="SparkX i7",
            width_mm=260,
            depth_mm=260,
            height_mm=260,
            is_default=True,
        )
        session.add(printer)
        session.commit()
        printers = [printer]
    else:
        _ensure_default(session, user.id)
        session.commit()
    return jsonify(printers=[printer.public_data() for printer in printers], default_printer_id=next((printer.id for printer in printers if printer.is_default), printers[0].id)), 200


@printers_bp.post("")
def create_printer():
    user, auth_error = _current_user()
    if auth_error:
        return auth_error
    try:
        name, dimensions = _payload()
    except ValueError as error:
        if isinstance(error.args[0], tuple):
            message, fields = error.args[0]
            return _error("validation_error", message, 400, fields)
        return _error("validation_error", str(error), 400)

    session = get_session()
    existing = session.query(Printer).filter_by(user_id=user.id).count()
    printer = Printer(user_id=user.id, name=name, is_default=existing == 0, **dimensions)
    session.add(printer)
    session.commit()
    return jsonify(printer=printer.public_data()), 201


@printers_bp.put("/<int:printer_id>")
def update_printer(printer_id: int):
    user, auth_error = _current_user()
    if auth_error:
        return auth_error
    try:
        name, dimensions = _payload()
    except ValueError as error:
        if isinstance(error.args[0], tuple):
            message, fields = error.args[0]
            return _error("validation_error", message, 400, fields)
        return _error("validation_error", str(error), 400)

    session = get_session()
    printer = session.query(Printer).filter_by(id=printer_id, user_id=user.id).one_or_none()
    if printer is None:
        return _error("printer_not_found", "Impressora não encontrada.", 404)
    printer.name = name
    printer.width_mm = dimensions["width_mm"]
    printer.depth_mm = dimensions["depth_mm"]
    printer.height_mm = dimensions["height_mm"]
    session.commit()
    return jsonify(printer=printer.public_data()), 200


@printers_bp.delete("/<int:printer_id>")
def delete_printer(printer_id: int):
    user, auth_error = _current_user()
    if auth_error:
        return auth_error
    session = get_session()
    printer = session.query(Printer).filter_by(id=printer_id, user_id=user.id).one_or_none()
    if printer is None:
        return _error("printer_not_found", "Impressora não encontrada.", 404)
    session.delete(printer)
    session.flush()
    _ensure_default(session, user.id)
    session.commit()
    return jsonify(message="Impressora removida."), 200


@printers_bp.post("/<int:printer_id>/default")
def set_default_printer(printer_id: int):
    user, auth_error = _current_user()
    if auth_error:
        return auth_error
    session = get_session()
    printer = session.query(Printer).filter_by(id=printer_id, user_id=user.id).one_or_none()
    if printer is None:
        return _error("printer_not_found", "Impressora não encontrada.", 404)
    for item in session.query(Printer).filter_by(user_id=user.id).all():
        item.is_default = item.id == printer_id
    session.commit()
    return jsonify(printer=printer.public_data()), 200


@printers_bp.post("/<int:printer_id>/duplicate")
def duplicate_printer(printer_id: int):
    user, auth_error = _current_user()
    if auth_error:
        return auth_error
    session = get_session()
    printer = session.query(Printer).filter_by(id=printer_id, user_id=user.id).one_or_none()
    if printer is None:
        return _error("printer_not_found", "Impressora não encontrada.", 404)
    duplicate = Printer(user_id=user.id, name=f"{printer.name} (Cópia)", width_mm=printer.width_mm, depth_mm=printer.depth_mm, height_mm=printer.height_mm, is_default=False)
    session.add(duplicate)
    session.commit()
    return jsonify(printer=duplicate.public_data()), 201
