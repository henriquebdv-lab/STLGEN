from io import BytesIO
import logging

from flask import Blueprint, jsonify, request, send_file
from sqlalchemy.exc import SQLAlchemyError

from app.db.database import get_session
from app.schemas.catalog import CatalogValidationError
from app.services.auth.service import AuthenticationError, get_current_user
from app.services.catalog import CatalogModelNotFound
from app.services.exports import ExportService, ExportValidationError
from app.models.printer import Printer


exports_bp = Blueprint("exports", __name__)
logger = logging.getLogger(__name__)
export_service = ExportService()


def _error(code: str, message: str, status_code: int, fields: dict[str, str] | None = None):
    body = {"error": {"code": code, "message": message}}
    if fields:
        body["error"]["fields"] = fields
    return jsonify(body), status_code


def _require_authenticated_user():
    session = get_session()
    try:
        return get_current_user(session), None
    except AuthenticationError as error:
        return None, _error(error.code, str(error), error.status_code)
    except SQLAlchemyError:
        logger.exception("Could not verify the export session")
        return None, _error("session_unavailable", "Não foi possível verificar a sessão.", 503)


def _download(model_id: str, format_name: str):
    user, auth_error = _require_authenticated_user()
    if auth_error is not None:
        return auth_error
    if user is None:
        return _error("authentication_required", "Autenticação necessária.", 401)

    body = request.get_json(silent=True)
    if not isinstance(body, dict) or not isinstance(body.get("parameters"), dict):
        return _error("validation_error", "Envie um objeto parameters.", 400)

    printer_profile = body.get("printer")
    selected_printer = None
    if isinstance(printer_profile, dict):
        try:
            selected_printer = {
                "width_mm": float(printer_profile["width_mm"]),
                "depth_mm": float(printer_profile["depth_mm"]),
                "height_mm": float(printer_profile["height_mm"]),
            }
        except (KeyError, TypeError, ValueError):
            return _error("validation_error", "Perfil de impressora inválido.", 400)
    else:
        session = get_session()
        printer = session.query(Printer).filter_by(user_id=user.id, is_default=True).one_or_none()
        if printer is not None:
            selected_printer = printer.public_data()

    try:
        result = export_service.export(
            model_id,
            body["parameters"],
            format_name,
            selected_printer,
            body.get("export_resolution", "high"),
        )
    except CatalogModelNotFound as error:
        return _error("model_not_found", str(error), 404)
    except CatalogValidationError as error:
        return _error("validation_error", str(error), 400, error.fields)
    except ExportValidationError as error:
        return _error("export_validation_error", str(error), 422, error.fields)
    except (OSError, ValueError, RuntimeError):
        logger.exception("Export failed for %s as %s", model_id, format_name)
        return _error("generation_failed", "Não foi possível gerar o arquivo.", 422)

    mime_types = {"stl": "model/stl", "obj": "text/plain", "3mf": "application/vnd.ms-package.3dmanufacturing-3dmodel+xml"}
    response = send_file(
        BytesIO(result.data),
        mimetype=mime_types[format_name],
        as_attachment=True,
        download_name=result.filename,
        max_age=0,
    )
    response.headers["X-HBDV-Format"] = result.format
    response.headers["X-HBDV-File-Name"] = result.filename
    response.headers["X-HBDV-File-Size"] = str(result.size)
    response.headers["X-HBDV-Generated-At"] = result.generated_at
    response.headers["X-HBDV-Model"] = model_id
    response.headers["X-HBDV-Width-MM"] = f"{result.width_mm:.3f}"
    response.headers["X-HBDV-Depth-MM"] = f"{result.depth_mm:.3f}"
    response.headers["X-HBDV-Height-MM"] = f"{result.height_mm:.3f}"
    response.headers["X-HBDV-Printer-Exceeded"] = "true" if result.printer_exceeded else "false"
    response.headers["X-HBDV-Resolution-Segments"] = str(result.resolution_segments)
    return response


@exports_bp.post("/models/<model_id>/stl")
def download_stl(model_id: str):
    return _download(model_id, "stl")


@exports_bp.post("/models/<model_id>/obj")
def download_obj(model_id: str):
    return _download(model_id, "obj")


@exports_bp.post("/models/<model_id>/3mf")
def download_3mf(model_id: str):
    return _download(model_id, "3mf")
