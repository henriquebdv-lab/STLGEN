from copy import deepcopy

from flask import Blueprint, jsonify, request
from sqlalchemy.exc import SQLAlchemyError

from app.db.database import get_session
from app.models.project import Project, ProjectVersion
from app.services.auth.service import AuthenticationError, get_current_user


projects_bp = Blueprint("projects", __name__) 


def _error(code: str, message: str, status: int, fields: dict[str, str] | None = None):
    body = {"error": {"code": code, "message": message}}
    if fields:
        body["error"]["fields"] = fields
    return jsonify(body), status


def _current_user():
    session = get_session()
    try:
        return get_current_user(session), None
    except AuthenticationError as error:
        return None, _error(error.code, str(error), error.status_code)
    except SQLAlchemyError:
        return None, _error("session_unavailable", "Não foi possível verificar a sessão.", 503)


def _payload(body: object) -> dict:
    if not isinstance(body, dict):
        raise ValueError("Envie um objeto JSON.")
    name = body.get("name")
    model_id = body.get("model_id")
    parameters = body.get("parameters")
    if not isinstance(name, str) or not name.strip():
        raise ValueError("O nome do projeto é obrigatório.")
    if not isinstance(model_id, str) or not model_id:
        raise ValueError("O modelo do projeto é obrigatório.")
    if not isinstance(parameters, dict):
        raise ValueError("Os parâmetros do projeto devem ser um objeto.")
    fixture = body.get("fixture")
    if not isinstance(fixture, dict):
        fixture = {}
    return {
        "name": name.strip()[:160],
        "model_id": model_id,
        "parameters": deepcopy(parameters),
        "style": body.get("style") if isinstance(body.get("style"), str) else None,
        "texture": body.get("texture") if isinstance(body.get("texture"), str) else None,
        "pattern": body.get("pattern") if isinstance(body.get("pattern"), str) else None,
        "fixture": deepcopy(fixture),
        "printer_id": body.get("printer_id") if isinstance(body.get("printer_id"), int) else None,
        "preview_resolution": body.get("preview_resolution", 64) if isinstance(body.get("preview_resolution", 64), int) else 64,
        "export_resolution": body.get("export_resolution", 128) if isinstance(body.get("export_resolution", 128), int) else 128,
    }


def _snapshot(project: Project) -> dict:
    data = project.public_data()
    data.pop("id", None)
    data.pop("created_at", None)
    data.pop("updated_at", None)
    return deepcopy(data)


def _next_version(session: object, project: Project) -> int:
    latest = session.query(ProjectVersion).filter_by(project_id=project.id).order_by(ProjectVersion.version.desc()).first()
    return (latest.version if latest else 0) + 1


def _create_version(session: object, project: Project) -> ProjectVersion:
    version = _next_version(session, project)
    item = ProjectVersion(project_id=project.id, version=version, name=project.name, snapshot=_snapshot(project))
    session.add(item)
    return item


@projects_bp.get("")
def list_projects():
    user, auth_error = _current_user()
    if auth_error:
        return auth_error
    session = get_session()
    projects = session.query(Project).filter_by(user_id=user.id).order_by(Project.updated_at.desc()).all()
    return jsonify(projects=[project.public_data() for project in projects]), 200


@projects_bp.post("")
def create_project():
    user, auth_error = _current_user()
    if auth_error:
        return auth_error
    try:
        data = _payload(request.get_json(silent=True))
    except ValueError as error:
        return _error("validation_error", str(error), 400)
    session = get_session()
    project = Project(user_id=user.id, **data)
    session.add(project)
    session.flush()
    _create_version(session, project)
    session.commit()
    return jsonify(project=project.public_data()), 201


@projects_bp.get("/<int:project_id>")
def get_project(project_id: int):
    user, auth_error = _current_user()
    if auth_error:
        return auth_error
    session = get_session()
    project = session.query(Project).filter_by(id=project_id, user_id=user.id).one_or_none()
    if project is None:
        return _error("project_not_found", "Projeto não encontrado.", 404)
    return jsonify(project=project.public_data()), 200


@projects_bp.put("/<int:project_id>")
def update_project(project_id: int):
    user, auth_error = _current_user()
    if auth_error:
        return auth_error
    try:
        data = _payload(request.get_json(silent=True))
    except ValueError as error:
        return _error("validation_error", str(error), 400)
    session = get_session()
    project = session.query(Project).filter_by(id=project_id, user_id=user.id).one_or_none()
    if project is None:
        return _error("project_not_found", "Projeto não encontrado.", 404)
    for key, value in data.items():
        setattr(project, key, value)
    session.flush()
    _create_version(session, project)
    session.commit()
    return jsonify(project=project.public_data()), 200


@projects_bp.post("/<int:project_id>/duplicate")
def duplicate_project(project_id: int):
    user, auth_error = _current_user()
    if auth_error:
        return auth_error
    session = get_session()
    project = session.query(Project).filter_by(id=project_id, user_id=user.id).one_or_none()
    if project is None:
        return _error("project_not_found", "Projeto não encontrado.", 404)
    data = project.public_data()
    duplicate = Project(
        user_id=user.id,
        name=f"{project.name} (Cópia)",
        model_id=project.model_id,
        parameters=deepcopy(project.parameters),
        style=project.style,
        texture=project.texture,
        pattern=project.pattern,
        fixture=deepcopy(project.fixture),
        printer_id=project.printer_id,
        preview_resolution=project.preview_resolution,
        export_resolution=project.export_resolution,
    )
    session.add(duplicate)
    session.flush()
    _create_version(session, duplicate)
    session.commit()
    return jsonify(project=duplicate.public_data()), 201


@projects_bp.delete("/<int:project_id>")
def delete_project(project_id: int):
    user, auth_error = _current_user()
    if auth_error:
        return auth_error
    session = get_session()
    project = session.query(Project).filter_by(id=project_id, user_id=user.id).one_or_none()
    if project is None:
        return _error("project_not_found", "Projeto não encontrado.", 404)
    session.delete(project)
    session.commit()
    return jsonify(message="Projeto excluído."), 200


@projects_bp.get("/<int:project_id>/versions")
def list_project_versions(project_id: int):
    user, auth_error = _current_user()
    if auth_error:
        return auth_error
    session = get_session()
    project = session.query(Project).filter_by(id=project_id, user_id=user.id).one_or_none()
    if project is None:
        return _error("project_not_found", "Projeto não encontrado.", 404)
    versions = session.query(ProjectVersion).filter_by(project_id=project.id).order_by(ProjectVersion.version.desc()).all()
    return jsonify(versions=[version.public_data() for version in versions]), 200


@projects_bp.post("/<int:project_id>/versions/<int:version>/restore")
def restore_project_version(project_id: int, version: int):
    user, auth_error = _current_user()
    if auth_error:
        return auth_error
    session = get_session()
    project = session.query(Project).filter_by(id=project_id, user_id=user.id).one_or_none()
    if project is None:
        return _error("project_not_found", "Projeto não encontrado.", 404)
    item = session.query(ProjectVersion).filter_by(project_id=project.id, version=version).one_or_none()
    if item is None:
        return _error("version_not_found", "Versão não encontrada.", 404)
    snapshot = deepcopy(item.snapshot)
    for key in ("name", "model_id", "parameters", "style", "texture", "pattern", "fixture", "printer_id", "preview_resolution", "export_resolution"):
        if key in snapshot:
            setattr(project, key, snapshot[key])
    session.flush()
    _create_version(session, project)
    session.commit()
    return jsonify(project=project.public_data()), 200
