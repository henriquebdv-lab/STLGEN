import logging
from typing import Any

from flask import Flask, current_app, request
from flask_socketio import SocketIO, emit
from sqlalchemy.exc import SQLAlchemyError

from app.schemas.preview import PreviewPayloadError, parse_preview_update
from app.services.auth.service import AuthenticationError, get_current_user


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
