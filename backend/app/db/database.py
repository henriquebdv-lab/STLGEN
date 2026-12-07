from pathlib import Path

from flask import Flask, current_app, g
from sqlalchemy import create_engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.engine import Engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker
from sqlalchemy.pool import StaticPool


class Base(DeclarativeBase):
    pass


class Database:
    def __init__(self, database_url: str) -> None:
        connect_args = {"check_same_thread": False} if database_url.startswith("sqlite:") else {}
        engine_options: dict[str, object] = {
            "connect_args": connect_args,
            "future": True,
            "pool_pre_ping": True,
        }
        if database_url in {"sqlite://", "sqlite:///:memory:"}:
            engine_options["poolclass"] = StaticPool
        elif database_url.startswith("sqlite:///"):
            path = database_url.removeprefix("sqlite:///")
            if path and not path.startswith(":memory:"):
                Path(path).expanduser().resolve().parent.mkdir(parents=True, exist_ok=True)

        self.engine: Engine = create_engine(database_url, **engine_options)
        self.session_factory = sessionmaker(
            bind=self.engine,
            autoflush=False,
            expire_on_commit=False,
            class_=Session,
        )

    def init_app(self, app: Flask) -> None:
        from app import models  # noqa: F401

        with app.app_context():
            Base.metadata.create_all(self.engine)

    def remove_session(self) -> None:
        session = g.pop("hbdv_session", None)
        if session is not None:
            session.close()


def get_session() -> Session:
    session = g.get("hbdv_session")
    if session is None:
        session = current_app.extensions["hbdv_database"].session_factory()
        g.hbdv_session = session
    return session
