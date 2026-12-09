from __future__ import annotations

from typing import Any

import cadquery as cq

from app.design.profiles import VASE_PROFILE
from app.design.contracts import validate_composed_design
from app.cadquery.shared.geometry import (
    make_hollow_vessel,
    make_low_poly_vessel,
    make_profiled_vessel,
)
from app.design.resolution import resolve_segments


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
    shape = str(parameters.get("shape", "escandinavo"))
    texture = str(parameters.get("texture", "fibra_natural"))
    pattern = str(parameters.get("pattern", "ondas"))
    style = str(parameters.get("style", "escandinavo"))
    validate_composed_design(shape, texture, pattern, style)

    resolution_segments = resolve_segments(parameters.get("resolution_segments", 64), 64)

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
        shape = "cachepot"
        validate_composed_design(shape, texture, pattern, style)
        return make_profiled_vessel(
            height=height,
            wall_thickness=wall,
            sides=32,
            rounding=float(parameters["rounding"]),
            outer_sections=VASE_PROFILE(shape, height, bottom_radius, top_radius),
        )

    if model_id not in {"vase.spiral", "vase.faceted", "vase.low_poly", "vase.cachepot"}:
        bottom_radius = bottom / 2
        top_radius = top / 2
        sides = 32 if shape in {"escandinavo", "organico", "moderno", "minimalista"} else sides
        return make_profiled_vessel(
            height=height,
            wall_thickness=wall,
            sides=sides,
            rounding=float(parameters["rounding"]),
            outer_sections=VASE_PROFILE(shape, height, bottom_radius, top_radius),
        )

    bottom_radius = bottom / 2
    top_radius = top / 2
    profile_shape = shape if shape in {"escandinavo", "organico", "moderno", "geometrico", "minimalista", "cachepot"} else "escandinavo"
    outer_sections = VASE_PROFILE(profile_shape, height, bottom_radius, top_radius)

    if low_poly:
        return make_profiled_vessel(
            height=height,
            wall_thickness=wall,
            sides=max(4, min(sides, 32)),
            rounding=float(parameters["rounding"]),
            outer_sections=outer_sections,
        )

    return make_hollow_vessel(
        height=height,
        bottom_diameter=bottom,
        top_diameter=top,
        wall_thickness=wall,
        sides=max(3, min(sides, resolution_segments, 32)),
        twist_degrees=twist,
        rounding=float(parameters["rounding"]),
    )
