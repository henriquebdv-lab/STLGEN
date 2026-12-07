from __future__ import annotations

from typing import Any

import cadquery as cq

from app.cadquery.shared.geometry import validate_solid
from app.cadquery.shared.svg import extrude_svg


def generate(model_id: str, parameters: dict[str, Any]) -> cq.Workplane:
    if model_id == "custom.svg_extrusion":
        return extrude_svg(
            str(parameters["svgMarkup"]),
            float(parameters["width"]),
            float(parameters["thickness"]),
        )
    if model_id == "custom.text_3d":
        result = cq.Workplane("XY").text(
            str(parameters["text"]),
            float(parameters["fontSize"]),
            float(parameters["thickness"]),
            font=str(parameters["font"]),
            kind="regular",
            halign="center",
            valign="center",
            combine=True,
        )
        validate_solid(result)
        return result
    raise ValueError(f"Modelo customizado desconhecido: {model_id}.")
