import logging
from typing import Any

from flask import Flask, current_app, request
from flask_socketio import SocketIO, emit
from sqlalchemy.exc import SQLAlchemyError

from app.cadquery.shared.geometry import GeometryError, mesh_payload
from app.design.resolution import ResolutionError, resolve_profile
from app.schemas.catalog import CatalogValidationError
from app.schemas.catalog_preview import (
    CatalogPreviewPayloadError,
    parse_catalog_preview,
)
from app.schemas.preview import PreviewPayloadError, parse_preview_update
from app.services.auth.service import AuthenticationError, get_current_user
from app.services.catalog import CatalogModelNotFound, generate_model


logger = logging.getLogger(__name__)
socketio = SocketIO()


def initialize_socketio(app: Flask) -> None:
    socketio.init_app(
        app,
        async_mode="threading",
        path=app.config["SOCKETIO_PATH"],
        cors_allowed_origins=app.config["CORS_ORIGINS"],
        logger=app.config["TESTING"],
        engineio_logger=app.config["TESTING"],
    )
    app.extensions["hbdv_socketio"] = socketio


def _require_authenticated_session() -> None:
    database = current_app.extensions["hbdv_database"]
    session = database.session_factory()
    try:
        get_current_user(session)
    finally:
        session.close()


@socketio.on("connect", namespace="/preview")
def connect_preview(_auth: dict[str, Any] | None = None) -> bool | None:
    try:
        _require_authenticated_session()
    except AuthenticationError:
        return False
    except SQLAlchemyError:
        logger.exception("Preview WebSocket authentication failed")
        return False
    return None


@socketio.on("preview:parameters", namespace="/preview")
def receive_preview_parameters(payload: Any) -> None:
    try:
        _require_authenticated_session()
    except AuthenticationError:
        emit(
            "preview:ack",
            {
                "protocol_version": 1,
                "status": "rejected",
                "message": "Sessão inválida. Entre novamente.",
            },
            to=request.sid,
        )
        return
    except SQLAlchemyError:
        logger.exception("Could not verify preview WebSocket session")
        emit(
            "preview:ack",
            {
                "protocol_version": 1,
                "status": "rejected",
                "message": "Não foi possível verificar a sessão.",
            },
            to=request.sid,
        )
        return

    try:
        update = parse_preview_update(payload)
    except PreviewPayloadError as error:
        emit(
            "preview:ack",
            {
                "protocol_version": 1,
                "request_id": payload.get("request_id") if isinstance(payload, dict) else None,
                "revision": payload.get("revision") if isinstance(payload, dict) else None,
                "status": "rejected",
                "message": str(error),
            },
            to=request.sid,
        )
        return

    emit(
        "preview:ack",
        {
            "protocol_version": update["protocol_version"],
            "request_id": update["request_id"],
            "revision": update["revision"],
            "status": "accepted",
            "stage": "client-preview",
        },
        to=request.sid,
    )


def _emit_catalog_rejection(
    message: str,
    *,
    request_id: Any = None,
    revision: Any = None,
    fields: dict[str, str] | None = None,
) -> None:
    response: dict[str, Any] = {
        "protocol_version": 1,
        "request_id": request_id,
        "revision": revision,
        "status": "rejected",
        "message": message,
    }
    if fields:
        response["fields"] = fields
    emit("catalog:mesh", response, to=request.sid)


@socketio.on("catalog:preview", namespace="/preview")
def receive_catalog_preview(payload: Any) -> None:
    try:
        _require_authenticated_session()
    except AuthenticationError:
        _emit_catalog_rejection("Sessão inválida. Entre novamente.")
        return
    except SQLAlchemyError:
        logger.exception("Could not verify catalog preview WebSocket session")
        _emit_catalog_rejection("Não foi possível verificar a sessão.")
        return

    request_id = payload.get("request_id") if isinstance(payload, dict) else None
    revision = payload.get("revision") if isinstance(payload, dict) else None
    model_id = "unknown"
    try:
        update = parse_catalog_preview(payload)
        model_id = update["model_id"]
        resolution_profile = resolve_profile(update["preview_resolution"], "medium")
        preview_payload = {**update["parameters"], "resolution_segments": resolution_profile.segments}
        spec, parameters, workplane = generate_model(model_id, preview_payload)
        mesh = mesh_payload(
            workplane,
            linear_tolerance=resolution_profile.linear_tolerance,
            angular_tolerance=resolution_profile.angular_tolerance,
            resolution_segments=resolution_profile.segments,
        )
    except (CatalogPreviewPayloadError, ResolutionError) as error:
        _emit_catalog_rejection(str(error), request_id=request_id, revision=revision)
        return
    except CatalogModelNotFound as error:
        _emit_catalog_rejection(str(error), request_id=request_id, revision=revision)
        return
    except CatalogValidationError as error:
        _emit_catalog_rejection(
            str(error),
            request_id=request_id,
            revision=revision,
            fields=error.fields,
        )
        return
    except GeometryError as error:
        _emit_catalog_rejection(
            str(error), request_id=request_id, revision=revision
        )
        return
    except (ValueError, RuntimeError):
        logger.exception("CAD preview generation failed for %s", model_id)
        _emit_catalog_rejection(
            "Não foi possível gerar o preview CAD.",
            request_id=request_id,
            revision=revision,
        )
        return

    emit(
        "catalog:mesh",
        {
            "protocol_version": 1,
            "request_id": update["request_id"],
            "revision": update["revision"],
            "model_id": spec.id,
            "status": "accepted",
            "parameters": parameters,
            "mesh": mesh,
        },
        to=request.sid,
    )
