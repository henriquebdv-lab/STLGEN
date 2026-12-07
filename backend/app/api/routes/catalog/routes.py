from io import BytesIO
import logging
from typing import Any

from flask import Blueprint, jsonify, request, send_file
from sqlalchemy.exc import SQLAlchemyError

from app.cadquery.shared.geometry import (
    GeometryError,
    export_stl_bytes,
    mesh_payload,
)
from app.db.database import get_session
from app.schemas.catalog import CatalogValidationError
from app.services.auth.service import AuthenticationError, get_current_user
from app.services.catalog import (
    CatalogModelNotFound,
    generate_model,
    list_model_specs,
)


catalog_bp = Blueprint("catalog", __name__)
logger = logging.getLogger(__name__)


def _error(
    code: str, message: str, status_code: int, fields: dict[str, str] | None = None
) -> tuple[Any, int]:
    body: dict[str, Any] = {"error": {"code": code, "message": message}}
    if fields:
        body["error"]["fields"] = fields
    return jsonify(body), status_code


def _require_authenticated_user() -> tuple[Any | None, tuple[Any, int] | None]:
    session = get_session()
    try:
        return get_current_user(session), None
    except AuthenticationError as error:
        return None, _error(error.code, str(error), error.status_code)
    except SQLAlchemyError:
        logger.exception("Could not verify the catalog session")
        return None, _error(
            "session_unavailable", "Não foi possível verificar a sessão.", 503
        )


@catalog_bp.get("/models")
def get_catalog_models() -> tuple[Any, int]:
    user, auth_error = _require_authenticated_user()
    if auth_error is not None:
        return auth_error
    if user is None:
        return _error("authentication_required", "Autenticação necessária.", 401)

    specs = list_model_specs()
    categories: dict[str, dict[str, Any]] = {}
    for spec in specs:
        category = categories.setdefault(
            spec.category,
            {"id": spec.category, "name": spec.category_label, "models": []},
        )
        category["models"].append(spec.public_data())
    return jsonify(categories=list(categories.values()), models=[spec.public_data() for spec in specs]), 200


@catalog_bp.post("/models/<model_id>/mesh")
def generate_catalog_mesh(model_id: str) -> tuple[Any, int]:
    user, auth_error = _require_authenticated_user()
    if auth_error is not None:
        return auth_error
    if user is None:
        return _error("authentication_required", "Autenticação necessária.", 401)

    body = request.get_json(silent=True)
    if not isinstance(body, dict) or body.keys() != {"parameters"}:
        return _error("validation_error", "Envie somente o objeto parameters.", 400)
    try:
        spec, parameters, workplane = generate_model(model_id, body["parameters"])
        mesh = mesh_payload(workplane)
    except CatalogModelNotFound as error:
        return _error("model_not_found", str(error), 404)
    except CatalogValidationError as error:
        return _error("validation_error", str(error), 400, error.fields)
    except GeometryError as error:
        return _error("invalid_geometry", str(error), 422)
    except (ValueError, RuntimeError):
        logger.exception("CAD mesh generation failed for %s", model_id)
        return _error(
            "generation_failed", "Não foi possível gerar a malha do modelo.", 422
        )

    return jsonify(
        model_id=spec.id,
        name=spec.name,
        parameters=parameters,
        mesh=mesh,
    ), 200


@catalog_bp.post("/models/<model_id>/stl")
def generate_catalog_stl(model_id: str) -> Any:
    user, auth_error = _require_authenticated_user()
    if auth_error is not None:
        return auth_error
    if user is None:
        return _error("authentication_required", "Autenticação necessária.", 401)

    body = request.get_json(silent=True)
    if not isinstance(body, dict) or body.keys() != {"parameters"}:
        return _error("validation_error", "Envie somente o objeto parameters.", 400)
    try:
        spec, parameters, workplane = generate_model(model_id, body["parameters"])
        stl = export_stl_bytes(workplane)
    except CatalogModelNotFound as error:
        return _error("model_not_found", str(error), 404)
    except CatalogValidationError as error:
        return _error("validation_error", str(error), 400, error.fields)
    except GeometryError as error:
        return _error("invalid_geometry", str(error), 422)
    except (OSError, ValueError, RuntimeError):
        logger.exception("STL generation failed for %s", model_id)
        return _error(
            "generation_failed", "Não foi possível gerar o arquivo STL.", 422
        )

    filename = f"{spec.id.replace('.', '-')}.stl"
    response = send_file(
        BytesIO(stl),
        mimetype="model/stl",
        as_attachment=True,
        download_name=filename,
        max_age=0,
    )
    response.headers["X-HBDV-Model"] = spec.id
    response.headers["X-HBDV-Parameter-Count"] = str(len(parameters))
    return response
