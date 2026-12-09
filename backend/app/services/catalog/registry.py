from __future__ import annotations

from typing import Callable

import cadquery as cq

from app.schemas.catalog import (
    CatalogValidationError,
    ModelSpec,
    validate_parameters,
)
from app.services.catalog import (
    containers,
    custom,
    desk_accessories,
    lamps,
    organizers,
    supports,
    trays,
    vases,
)


class CatalogModelNotFound(LookupError):
    pass


_CATEGORY_SERVICES: dict[
    str, Callable[[str, dict[str, float | int | str]], cq.Workplane]
] = {
    "containers": containers.generate,
    "custom": custom.generate,
    "desk_accessories": desk_accessories.generate,
    "lamps": lamps.generate,
    "organizers": organizers.generate,
    "supports": supports.generate,
    "trays": trays.generate,
    "vases": vases.generate,
}
_MODEL_SPECS = {
    spec.id: spec
    for service in (
        vases,
        lamps,
        containers,
        custom,
        desk_accessories,
        organizers,
        trays,
        supports,
    )
    for spec in service.MODELS
}


def list_model_specs() -> list[ModelSpec]:
    return list(_MODEL_SPECS.values())


def get_model_spec(model_id: str) -> ModelSpec:
    try:
        return _MODEL_SPECS[model_id]
    except KeyError as error:
        raise CatalogModelNotFound("Modelo não encontrado no catálogo.") from error


def generate_model(
    model_id: str, payload: object
) -> tuple[ModelSpec, dict[str, float | int | str], cq.Workplane]:
    spec = get_model_spec(model_id)
    internal_resolution = None
    catalog_payload = payload
    if isinstance(payload, dict) and "resolution_segments" in payload:
        catalog_payload = {
            key: value for key, value in payload.items() if key != "resolution_segments"
        }
        internal_resolution = payload["resolution_segments"]
    parameters = validate_parameters(spec, catalog_payload)
    if (
        spec.category == "lamps"
        and int(parameters.get("columns", 0)) * int(parameters.get("rows", 0)) > 320
    ):
        raise CatalogValidationError(
            "O padrão do abajur pode conter no máximo 320 aberturas.",
            {"columns": "Reduza a quantidade total de aberturas."},
        )
    if internal_resolution is not None:
        parameters["resolution_segments"] = internal_resolution
    generator = _CATEGORY_SERVICES[spec.category]
    return spec, parameters, generator(model_id, parameters)


__all__ = [
    "CatalogModelNotFound",
    "CatalogValidationError",
    "generate_model",
    "get_model_spec",
    "list_model_specs",
]
