from __future__ import annotations

from typing import Any

import cadquery as cq

from app.cadquery.shared.geometry import (
    make_hollow_vessel,
    make_low_poly_vessel,
    make_profiled_vessel,
)


MODEL_VARIANTS = {
    "vase.cylindrical": (0, 0, False),
    "vase.conical": (0, 0, False),
    "vase.hexagonal": (6, 0, False),
    "vase.octagonal": (8, 0, False),
    "vase.spiral": (0, 360, False),
    "vase.faceted": (12, 0, False),
    "vase.low_poly": (7, 0, True),
    "vase.cachepot": (0, 0, False),
}


def generate(model_id: str, parameters: dict[str, Any]) -> cq.Workplane:
    if model_id not in MODEL_VARIANTS:
        raise ValueError(f"Modelo de vaso desconhecido: {model_id}.")

    sides, twist, low_poly = MODEL_VARIANTS[model_id]
    top = float(parameters["topDiameter"])
    bottom = float(parameters["bottomDiameter"])
    height = float(parameters["height"])
    wall = float(parameters["wallThickness"])
    if model_id == "vase.cylindrical":
        top = bottom = (top + bottom) / 2
    if model_id == "vase.spiral":
        sides = int(parameters["faces"])
        twist = float(parameters.get("twist", 360))
    elif model_id == "vase.faceted":
        sides = int(parameters["faces"])
    elif model_id == "vase.low_poly":
        sides = int(parameters["faces"])

    if model_id == "vase.cachepot":
        bottom_radius = bottom / 2
        top_radius = top / 2
        return make_profiled_vessel(
            height=height,
            wall_thickness=wall,
            sides=32,
            rounding=float(parameters["rounding"]),
            outer_sections=[
                (0, bottom_radius),
                (height * 0.1, bottom_radius * 0.92),
                (height * 0.76, top_radius * 0.92),
                (height * 0.9, top_radius),
                (height, top_radius * 1.04),
            ],
        )

    if low_poly:
        return make_low_poly_vessel(
            height=height,
            bottom_diameter=bottom,
            top_diameter=top,
            wall_thickness=wall,
            sides=sides,
            rounding=float(parameters["rounding"]),
        )
    return make_hollow_vessel(
        height=height,
        bottom_diameter=bottom,
        top_diameter=top,
        wall_thickness=wall,
        sides=sides,
        twist_degrees=twist,
        rounding=float(parameters["rounding"]),
    )
