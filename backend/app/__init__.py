from typing import Any

from flask import Flask, jsonify, request
from flask_cors import CORS

from app.api.routes.auth.routes import auth_bp
from app.api.routes.catalog.routes import catalog_bp
from app.api.routes.exports.routes import exports_bp
from app.api.routes.printers.routes import printers_bp
from app.api.routes.projects.routes import projects_bp
from app.api.routes.presets.routes import presets_bp
from app.api.routes.websocket import register_websocket
from app.core.config import Config
from app.db.database import Database
from app.models import AuthSession, PasswordReset, User


def create_app(test_config: dict[str, Any] | None = None) -> Flask:
    app = Flask(__name__)
    app.config.from_object(Config)
    app.config.setdefault("MAX_CONTENT_LENGTH", 16 * 1024)
    if test_config:
        app.config.update(test_config)

    if not app.config["SQLALCHEMY_DATABASE_URI"].startswith("sqlite:"):
        raise RuntimeError("This release supports SQLite only.")
    if app.config["JWT_ACCESS_TOKEN_HOURS"] < 1 or app.config["RESET_TOKEN_MINUTES"] < 1:
        raise RuntimeError("JWT and password reset lifetimes must be positive.")

    if app.config["ENVIRONMENT"] == "production":
        for key in ("SECRET_KEY", "JWT_SECRET"):
            if (
                len(app.config[key]) < 32
                or app.config[key].startswith(
                    ("change-this", "replace-with", "local-development-only")
                )
            ):
                raise RuntimeError(f"{key} must be a production secret of at least 32 characters.")
        if app.config["SECRET_KEY"] == app.config["JWT_SECRET"]:
            raise RuntimeError("SECRET_KEY and JWT_SECRET must be different in production.")
        if not app.config["COOKIE_SECURE"]:
            raise RuntimeError("COOKIE_SECURE must be enabled in production.")

    database = Database(app.config["SQLALCHEMY_DATABASE_URI"])
    database.init_app(app)
    app.extensions["hbdv_database"] = database

    origins = app.config["CORS_ORIGINS"]
    CORS(app, resources={r"/api/*": {"origins": origins}}, supports_credentials=True, expose_headers=["X-HBDV-Format", "X-HBDV-File-Name", "X-HBDV-File-Size", "X-HBDV-Generated-At", "X-HBDV-Width-MM", "X-HBDV-Depth-MM", "X-HBDV-Height-MM", "X-HBDV-Printer-Exceeded", "X-HBDV-Resolution-Segments"])
    register_websocket(app)

    @app.before_request
    def enforce_auth_origin() -> tuple[Any, int] | None:
        auth_mutation = request.path.startswith("/api/auth/") and request.method in {
            "POST",
            "PUT",
            "PATCH",
            "DELETE",
        }
        catalog_mutation = request.path.startswith("/api/catalog/") and request.method == "POST"
        export_mutation = request.path.startswith("/api/exports/") and request.method == "POST"
        printer_mutation = request.path.startswith("/api/printers") and request.method in {"POST", "PUT", "DELETE"}
        project_mutation = request.path.startswith("/api/projects") and request.method in {"POST", "PUT", "DELETE"}
        preset_mutation = request.path.startswith("/api/presets") and request.method in {"POST", "PUT", "DELETE"}
        if (
            auth_mutation or catalog_mutation or export_mutation or printer_mutation or project_mutation or preset_mutation
        ):
            origin = request.headers.get("Origin")
            if origin and origin not in app.config["CORS_ORIGINS"]:
                return (
                    jsonify(
                        error={
                            "code": "origin_not_allowed",
                            "message": "Origem não autorizada.",
                        }
                    ),
                    403,
                )
            if request.mimetype != "application/json":
                return jsonify(error={"code": "unsupported_media_type", "message": "Envie JSON."}), 415
        return None

    @app.teardown_appcontext
    def remove_database_session(_error: BaseException | None = None) -> None:
        database.remove_session()

    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(catalog_bp, url_prefix="/api/catalog")
    app.register_blueprint(exports_bp, url_prefix="/api/exports")
    app.register_blueprint(printers_bp, url_prefix="/api/printers")
    app.register_blueprint(projects_bp, url_prefix="/api/projects")
    app.register_blueprint(presets_bp, url_prefix="/api/presets")

    @app.get("/api/health")
    def health() -> tuple[Any, int]:
        return jsonify(status="ok"), 200

    return app


__all__ = ["create_app"]
