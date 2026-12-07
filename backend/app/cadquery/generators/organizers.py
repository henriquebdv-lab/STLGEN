from __future__ import annotations

from typing import Any

import cadquery as cq

from app.cadquery.shared.geometry import add_rectangular_dividers, make_rounded_tray


def generate(model_id: str, parameters: dict[str, Any]) -> cq.Workplane:
    if model_id != "organizer.modular":
        raise ValueError(f"Modelo de organizador desconhecido: {model_id}.")
    width = float(parameters["width"])
    depth = float(parameters["depth"])
    height = float(parameters["height"])
    wall = float(parameters["wallThickness"])
    tray = make_rounded_tray(
        width=width,
        depth=depth,
        height=height,
        wall_thickness=wall,
        corner_radius=float(parameters["cornerRadius"]),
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
