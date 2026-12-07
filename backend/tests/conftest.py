import pytest

from app import create_app


@pytest.fixture()
def app():
    application = create_app(
        {
            "TESTING": True,
            "ENVIRONMENT": "test",
            "SQLALCHEMY_DATABASE_URI": "sqlite://",
            "SECRET_KEY": "test-flask-secret-with-at-least-32-characters",
            "JWT_SECRET": "different-test-jwt-secret-with-32-characters",
            "JWT_ISSUER": "hbdv-test",
            "JWT_ACCESS_TOKEN_HOURS": 1,
            "RESET_TOKEN_MINUTES": 30,
            "APP_PUBLIC_URL": "http://localhost:5173",
            "COOKIE_SECURE": False,
            "CORS_ORIGINS": ["http://localhost:5173"],
            "SMTP_HOST": "smtp.example.test",
            "SMTP_PORT": 587,
            "SMTP_FROM": "noreply@example.test",
            "SMTP_USERNAME": "",
            "SMTP_PASSWORD": "",
            "SMTP_USE_TLS": True,
        }
    )
    yield application
    application.extensions["hbdv_database"].engine.dispose()


@pytest.fixture()
def client(app):
    return app.test_client()
