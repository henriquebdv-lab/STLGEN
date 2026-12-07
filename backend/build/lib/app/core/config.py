import os
from pathlib import Path


BACKEND_DIR = Path(__file__).resolve().parents[2]
PROJECT_DIR = BACKEND_DIR.parent


def _default_database_url() -> str:
    database_path = PROJECT_DIR / "data" / "sqlite" / "hbdv.db"
    return f"sqlite:///{database_path.as_posix()}"


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY") or "local-development-only-flask-key"
    JWT_SECRET = os.environ.get("JWT_SECRET") or "local-development-only-jwt-key"
    JWT_ISSUER = os.environ.get("JWT_ISSUER", "hbdv-3d-studio")
    JWT_ACCESS_TOKEN_HOURS = int(os.environ.get("JWT_ACCESS_TOKEN_HOURS", "8"))
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", _default_database_url())
    CORS_ORIGINS = [
        origin.strip()
        for origin in os.environ.get("CORS_ORIGINS", "http://localhost:5173").split(",")
        if origin.strip()
    ]
    COOKIE_SECURE = os.environ.get("COOKIE_SECURE", "false").lower() == "true"
    COOKIE_NAME = "hbdv_access"
    COOKIE_SAMESITE = "Lax"
    COOKIE_PATH = "/api"
    SOCKETIO_PATH = "api/socket.io"
    RESET_TOKEN_MINUTES = int(os.environ.get("RESET_TOKEN_MINUTES", "30"))
    APP_PUBLIC_URL = os.environ.get("APP_PUBLIC_URL", "http://localhost:5173").rstrip("/")
    SMTP_HOST = os.environ.get("SMTP_HOST", "")
    SMTP_PORT = int(os.environ.get("SMTP_PORT", "587"))
    SMTP_USERNAME = os.environ.get("SMTP_USERNAME", "")
    SMTP_PASSWORD = os.environ.get("SMTP_PASSWORD", "")
    SMTP_FROM = os.environ.get("SMTP_FROM", "")
    SMTP_USE_TLS = os.environ.get("SMTP_USE_TLS", "true").lower() == "true"
    ENVIRONMENT = os.environ.get("ENVIRONMENT", "development")
