from copy import deepcopy

from flask import Blueprint, jsonify, request

from app.db.database import get_session
from app.models.preset import Preset
from app.services.auth.service import AuthenticationError, get_current_user


presets_bp = Blueprint("presets", __name__) 


def _error(code: str, message: str, status: int):
    return jsonify(error={"code": code, "message": message}), status


def _current_user():
    session = get_session()
    try:
        return get_current_user(session), None
    except AuthenticationError as error:
        return None, _error(error.code, str(error), error.status_code)


@presets_bp.get("")
def list_presets():
    user, auth_error = _current_user()
    if auth_error:
        return auth_error
    session = get_session()
    presets = session.query(Preset).filter_by(user_id=user.id).order_by(Preset.updated_at.desc()).all()
    return jsonify(presets=[preset.public_data() for preset in presets]), 200


@presets_bp.post("")
def create_preset():
    user, auth_error = _current_user()
    if auth_error:
        return auth_error
    body = request.get_json(silent=True)
    if not isinstance(body, dict) or not isinstance(body.get("name"), str) or not isinstance(body.get("model_id"), str):
        return _error("validation_error", "Envie nome e model_id válidos.", 400)
    parameters = body.get("parameters")
    if not isinstance(parameters, dict):
        parameters = {}
    fixture = body.get("fixture")
    if not isinstance(fixture, dict):
        fixture = {}
    session = get_session()
    preset = Preset(
        user_id=user.id,
        name=body["name"].strip()[:160],
        model_id=body["model_id"],
        parameters=deepcopy(parameters),
        fixture=deepcopy(fixture),
        printer_id=body.get("printer_id") if isinstance(body.get("printer_id"), int) else None,
    )
    session.add(preset)
    session.commit()
    return jsonify(preset=preset.public_data()), 201


@presets_bp.delete("/<int:preset_id>")
def delete_preset(preset_id: int):
    user, auth_error = _current_user()
    if auth_error:
        return auth_error
    session = get_session()
    preset = session.query(Preset).filter_by(id=preset_id, user_id=user.id).one_or_none()
    if preset is None:
        return _error("preset_not_found", "Preset não encontrado.", 404)
    session.delete(preset)
    session.commit()
    return jsonify(message="Preset excluído."), 200
