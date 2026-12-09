from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class Project(Base):
    __tablename__ = "projects"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    model_id: Mapped[str] = mapped_column(String(100), nullable=False)
    parameters: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    style: Mapped[str | None] = mapped_column(String(80), nullable=True)
    texture: Mapped[str | None] = mapped_column(String(80), nullable=True)
    pattern: Mapped[str | None] = mapped_column(String(80), nullable=True)
    fixture: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    printer_id: Mapped[int | None] = mapped_column(ForeignKey("printers.id", ondelete="SET NULL"), nullable=True)
    preview_resolution: Mapped[int] = mapped_column(Integer, nullable=False, default=64)
    export_resolution: Mapped[int] = mapped_column(Integer, nullable=False, default=128)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False)

    user: Mapped["User"] = relationship(back_populates="projects")
    printer: Mapped["Printer | None"] = relationship()
    versions: Mapped[list["ProjectVersion"]] = relationship(back_populates="project", cascade="all, delete-orphan", order_by="ProjectVersion.version.asc()")

    def public_data(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "model_id": self.model_id,
            "parameters": self.parameters,
            "style": self.style,
            "texture": self.texture,
            "pattern": self.pattern,
            "fixture": self.fixture,
            "printer_id": self.printer_id,
            "preview_resolution": self.preview_resolution,
            "export_resolution": self.export_resolution,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }


class ProjectVersion(Base):
    __tablename__ = "project_versions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    version: Mapped[int] = mapped_column(Integer, nullable=False)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    snapshot: Mapped[dict] = mapped_column(JSON, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)

    project: Mapped["Project"] = relationship(back_populates="versions")

    def public_data(self) -> dict:
        return {
            "id": self.id,
            "version": self.version,
            "name": self.name,
            "snapshot": self.snapshot,
            "created_at": self.created_at.isoformat(),
        }
