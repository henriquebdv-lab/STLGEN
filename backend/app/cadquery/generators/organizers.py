from __future__ import annotations

from typing import Any

import cadquery as cq

from app.cadquery.shared.geometry import add_rectangular_dividers, make_rounded_tray
from app.design.contracts import validate_composed_design


def generate(model_id: str, parameters: dict[str, Any]) -> cq.Workplane:
    if model_id != "organizer.modular":
        raise ValueError(f"Modelo de organizador desconhecido: {model_id}.")
    width = float(parameters["width"])
    depth = float(parameters["depth"])
    height = float(parameters["height"])
    wall = float(parameters["wallThickness"])
    shape = str(parameters.get("shape", "moderno"))
    texture = str(parameters.get("texture", "fibra_natural"))
    style = str(parameters.get("style", "minimalista"))
    validate_composed_design(shape, texture, None, style)

    corner_radius = float(parameters["cornerRadius"])
    if shape == "organico":
        corner_radius = min(depth, width, 35)
    elif shape == "geometrico":
        corner_radius = min(corner_radius, 4)

    tray = make_rounded_tray(
        width=width,
        depth=depth,
        height=height,
        wall_thickness=wall,
        corner_radius=corner_radius,
    )
    return add_rectangular_dividers(
        tray,
        width=width,
        depth=depth,
        height=height - wall,
        wall=wall,
        columns=int(parameters["columns"]),
        rows=int(parameters["rows"]),
    )
