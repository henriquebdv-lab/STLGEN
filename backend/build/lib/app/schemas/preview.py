import math
import uuid
from typing import Any


class PreviewPayloadError(ValueError):
    pass


def parse_preview_update(payload: Any) -> dict[str, Any]:
    if not isinstance(payload, dict):
        raise PreviewPayloadError("O evento deve conter um objeto.")
    if payload.keys() != {"protocol_version", "request_id", "revision", "parameters"}:
        raise PreviewPayloadError("O evento do preview não corresponde ao contrato.")
    if payload.get("protocol_version") != 1 or isinstance(payload.get("protocol_version"), bool):
        raise PreviewPayloadError("Versão do protocolo de preview não suportada.")

    request_id = payload.get("request_id")
    if not isinstance(request_id, str):
        raise PreviewPayloadError("request_id deve ser um UUID válido.")
    try:
        normalized_request_id = str(uuid.UUID(request_id))
    except ValueError as error:
        raise PreviewPayloadError("request_id deve ser um UUID válido.") from error

    revision = payload.get("revision")
    if not isinstance(revision, int) or isinstance(revision, bool) or revision < 1:
        raise PreviewPayloadError("revision deve ser um inteiro positivo.")

    parameters = payload.get("parameters")
    if not isinstance(parameters, dict):
        raise PreviewPayloadError("parameters deve ser um objeto.")
    expected_keys = {"height", "diameter", "wallThickness"}
    if parameters.keys() != expected_keys:
        raise PreviewPayloadError("Os parâmetros do preview não correspondem ao contrato.")

    validated: dict[str, float] = {}
    limits = {
        "height": (30.0, 240.0),
        "diameter": (30.0, 180.0),
        "wallThickness": (0.8, 8.0),
    }
    for name, (minimum, maximum) in limits.items():
        value = parameters[name]
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise PreviewPayloadError(f"{name} deve ser um número finito.")
        numeric_value = float(value)
        if not math.isfinite(numeric_value) or not minimum <= numeric_value <= maximum:
            raise PreviewPayloadError(f"{name} está fora dos limites permitidos.")
        validated[name] = numeric_value

    if validated["wallThickness"] * 2 >= validated["diameter"]:
        raise PreviewPayloadError("A espessura deve ser menor que o raio interno.")

    return {
        "protocol_version": 1,
        "request_id": normalized_request_id,
        "revision": revision,
        "parameters": validated,
    }
