from __future__ import annotations

import hashlib
import json
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

import cadquery as cq

from app.cadquery.shared.geometry import GeometryError, validate_solid
from app.design.resolution import ResolutionError, resolve_profile
from app.schemas.catalog import CatalogValidationError
from app.services.catalog.registry import generate_model
from app.services.exports.exporters import (
    ExportFormatError,
    ModelExporter,
    OBJExporter,
    STLExporter,
    ThreeMFExporter,
)


GENERATOR_VERSION = "phase6-v1"
EXPORTERS: dict[str, ModelExporter] = {
    "stl": STLExporter(),
    "obj": OBJExporter(),
    "3mf": ThreeMFExporter(),
}


class ExportValidationError(ValueError):
    def __init__(self, message: str, fields: dict[str, str] | None = None) -> None:
        super().__init__(message)
        self.fields = fields or {}


@dataclass(frozen=True)
class ExportResult:
    format: str
    filename: str
    data: bytes
    size: int
    generated_at: str
    width_mm: float = 0.0
    depth_mm: float = 0.0
    height_mm: float = 0.0
    printer_exceeded: bool = False
    resolution_segments: int = 128


def export_cache_root() -> Path:
    project_root = Path(__file__).resolve().parents[4]
    return project_root / "data" / "exports"


def cache_key(category: str, model_id: str, parameters: dict, format_name: str) -> str:
    payload = {
        "category": category,
        "model": model_id,
        "parameters": parameters,
        "generator_version": GENERATOR_VERSION,
        "format": format_name,
    }
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


class ExportService:
    def __init__(self, cache_root: Path | str | None = None) -> None:
        self.cache_root = Path(cache_root) if cache_root is not None else export_cache_root()
        self.cache_root.mkdir(parents=True, exist_ok=True)

    def _validate_geometry(self, workplane: cq.Workplane, parameters: dict) -> None:
        try:
            validate_solid(workplane)
        except GeometryError as error:
            raise ExportValidationError(str(error), {"geometry": str(error)}) from error

        bounds = workplane.val().BoundingBox()
        for name, size in (
            ("largura", bounds.xlen),
            ("profundidade", bounds.ylen),
            ("altura", bounds.zlen),
        ):
            if not size or size <= 0:
                raise ExportValidationError(
                    f"A dimensão de {name} deve ser positiva.",
                    {name: "Informe uma dimensão maior que zero."},
                )

        for key in ("wallThickness", "thickness"):
            value = parameters.get(key)
            if isinstance(value, (int, float)) and value <= 0:
                raise ExportValidationError(
                    "A espessura mínima deve ser positiva.",
                    {key: "Informe uma espessura maior que zero."},
                )

    def export(
        self,
        model_id: str,
        parameters: dict,
        format_name: str,
        printer: dict | None = None,
        export_resolution: int | str | None = None,
    ) -> ExportResult:
        normalized_format = format_name.lower().strip()
        exporter = EXPORTERS.get(normalized_format)
        if exporter is None:
            raise ExportValidationError(
                "Formato de exportação não suportado.",
                {"format": "Use STL, OBJ ou 3MF."},
            )

        try:
            resolution_profile = resolve_profile(export_resolution, "high")
        except ResolutionError as error:
            raise ExportValidationError(str(error), {"export_resolution": str(error)}) from error

        export_payload = {**parameters, "resolution_segments": resolution_profile.segments}
        spec, validated_parameters, workplane = generate_model(model_id, export_payload)
        self._validate_geometry(workplane, validated_parameters)
        bounds = workplane.val().BoundingBox()
        width_mm = float(bounds.xlen)
        depth_mm = float(bounds.ylen)
        height_mm = float(bounds.zlen)
        printer_exceeded = False
        if printer:
            printer_exceeded = (
                width_mm > float(printer["width_mm"])
                or depth_mm > float(printer["depth_mm"])
                or height_mm > float(printer["height_mm"])
            )

        cache_parameters = {**validated_parameters, "resolution_segments": resolution_profile.segments}
        key = cache_key(spec.category, spec.id, cache_parameters, normalized_format)
        cache_path = self.cache_root / f"{key}.{exporter.extension}"
        if cache_path.is_file():
            data = cache_path.read_bytes()
            generated_at = datetime.fromtimestamp(cache_path.stat().st_mtime, timezone.utc).isoformat()
        else:
            try:
                data = exporter.export(workplane, resolution_profile)
            except ExportFormatError as error:
                raise ExportValidationError(str(error), {"mesh": str(error)}) from error
            cache_path.write_bytes(data)
            generated_at = datetime.now(timezone.utc).isoformat()

        filename = f"{spec.id.replace('.', '-')}.{exporter.extension}"
        return ExportResult(
            format=normalized_format.upper(),
            filename=filename,
            data=data,
            size=len(data),
            generated_at=generated_at,
            width_mm=width_mm,
            depth_mm=depth_mm,
            height_mm=height_mm,
            printer_exceeded=printer_exceeded,
            resolution_segments=resolution_profile.segments,
        )
