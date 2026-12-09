from __future__ import annotations

import uuid
from typing import Any


class CatalogPreviewPayloadError(ValueError):
    pass


def parse_catalog_preview(payload: Any) -> dict[str, Any]:
    if not isinstance(payload, dict):
        raise CatalogPreviewPayloadError("O evento de geração não corresponde ao contrato.")
    required = {"protocol_version", "request_id", "revision", "model_id", "parameters"}
    allowed = required | {"preview_resolution"}
    if not required.issubset(payload.keys()) or not set(payload.keys()).issubset(allowed):
        raise CatalogPreviewPayloadError("O evento de geração não corresponde ao contrato.")
    if payload["protocol_version"] != 1 or isinstance(
        payload["protocol_version"], bool
    ):
        raise CatalogPreviewPayloadError("Versão do protocolo não suportada.")

    request_id = payload["request_id"]
    if not isinstance(request_id, str):
        raise CatalogPreviewPayloadError("request_id deve ser um UUID válido.")
    try:
        request_id = str(uuid.UUID(request_id))
    except ValueError as error:
        raise CatalogPreviewPayloadError(
            "request_id deve ser um UUID válido."
        ) from error

    revision = payload["revision"]
    if not isinstance(revision, int) or isinstance(revision, bool) or revision < 1:
        raise CatalogPreviewPayloadError("revision deve ser um inteiro positivo.")

    model_id = payload["model_id"]
    if not isinstance(model_id, str) or not 1 <= len(model_id) <= 100:
        raise CatalogPreviewPayloadError("model_id inválido.")
    parameters = payload["parameters"]
    if not isinstance(parameters, dict):
        raise CatalogPreviewPayloadError("parameters deve ser um objeto.")

    return {
        "protocol_version": 1,
        "request_id": request_id,
        "revision": revision,
        "model_id": model_id,
        "parameters": parameters,
        "preview_resolution": payload.get("preview_resolution", "medium"),
    }
