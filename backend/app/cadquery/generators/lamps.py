from __future__ import annotations

from math import cos, radians, sin
from typing import Any

import cadquery as cq

from app.cadquery.shared.geometry import make_profiled_vessel, validate_solid
from app.design.contracts import validate_composed_design
from app.design.fixtures import apply_lamp_fixture
from app.design.profiles import LAMP_PROFILE
from app.design.resolution import resolve_segments


def _perforated_shell(
    *,
    height: float,
    diameter: float,
    wall: float,
    hole_diameter: float,
    columns: int,
    rows: int,
    hexagonal: bool,
    geometric: bool = False,
    shape: str = "escandinavo",
    resolution_segments: int = 64,
) -> cq.Workplane:
    sections = LAMP_PROFILE(shape, height, diameter / 2, diameter * 0.58)
    shell = make_profiled_vessel(
        height=height,
        wall_thickness=wall,
        sides=resolution_segments,
        base_thickness=max(wall, 2.4),
        outer_sections=sections,
    )

    def radius_at(z: float) -> float:
        for index in range(1, len(sections)):
            lower_z, lower_radius = sections[index - 1]
            upper_z, upper_radius = sections[index]
            if z <= upper_z:
                ratio = (z - lower_z) / max(upper_z - lower_z, 0.001)
                return lower_radius + (upper_radius - lower_radius) * ratio
        return sections[-1][1]

    cutters: list[cq.Shape] = []
    for row in range(rows):
        z = height * (row + 1) / (rows + 1)
        radius = radius_at(z) - wall / 2
        phase = (row % 2) * 180 / columns
        for column in range(columns):
            angle = radians(phase + column * 360 / columns)
            size = hole_diameter
            if geometric:
                size *= 1.25 if (row + column) % 2 == 0 else 0.72
            direction = cq.Vector(cos(angle), sin(angle), 0)
            start = cq.Vector(
                (radius - wall - 2) * direction.x,
                (radius - wall - 2) * direction.y,
                z,
            )
            if hexagonal:
                cutter = (
                    cq.Workplane("XY")
                    .polygon(6, size)
                    .extrude(wall + 4)
                    .rotate((0, 0, 0), (0, 1, 0), 90)
                    .rotate((0, 0, 0), (0, 0, 1), phase + column * 360 / columns)
                    .translate((start.x, start.y, z - size / 2))
                    .val()
                )
            else:
                cutter = cq.Solid.makeCylinder(
                    size / 2,
                    wall + 4,
                    start,
                    direction,
                )
            cutters.append(cutter)
    result = shell.cut(cq.Compound.makeCompound(cutters))
    validate_solid(result)
    return result


def generate(model_id: str, parameters: dict[str, Any]) -> cq.Workplane:
    height = float(parameters["height"])
    diameter = float(parameters["diameter"])
    wall = float(parameters["wallThickness"])
    shape = str(parameters.get("shape", "escandinavo"))
    texture = str(parameters.get("texture", "fibra_natural"))
    pattern = str(parameters.get("pattern", "ondas"))
    style = str(parameters.get("style", "escandinavo"))
    validate_composed_design(shape, texture, pattern, style)

    outer_sections = LAMP_PROFILE(shape, height, diameter / 2, diameter * 0.58)
    resolution_segments = resolve_segments(parameters.get("resolution_segments", 64), 64)

    result: cq.Workplane
    if model_id in {"lamp.cylindrical", "lamp.spiral"}:
        sides = max(int(parameters.get("faces", 32)), resolution_segments)
        if model_id == "lamp.spiral":
            twist = float(parameters.get("twist", 240))
            sides = max(resolution_segments, max(12, min(32, int(twist / 20))))
        result = make_profiled_vessel(
            height=height,
            wall_thickness=wall,
            sides=sides,
            base_thickness=max(wall, 2.4),
            outer_sections=outer_sections,
        )
    elif model_id == "lamp.perforated":
        result = _perforated_shell(
            height=height,
            diameter=diameter,
            wall=wall,
            hole_diameter=float(parameters["openingSize"]),
            columns=int(parameters["columns"]),
            rows=int(parameters["rows"]),
            hexagonal=False,
            geometric=True,
            shape=shape,
            resolution_segments=resolution_segments,
        )
    elif model_id == "lamp.geometric":
        result = _perforated_shell(
            height=height,
            diameter=diameter,
            wall=wall,
            hole_diameter=float(parameters["openingSize"]),
            columns=int(parameters["columns"]),
            rows=int(parameters["rows"]),
            hexagonal=False,
            shape=shape,
            resolution_segments=resolution_segments,
        )
    elif model_id == "lamp.honeycomb":
        result = _perforated_shell(
            height=height,
            diameter=diameter,
            wall=wall,
            hole_diameter=float(parameters["openingSize"]),
            columns=int(parameters["columns"]),
            rows=int(parameters["rows"]),
            hexagonal=True,
            shape=shape,
            resolution_segments=resolution_segments,
        )
    else:
        raise ValueError(f"Modelo de abajur desconhecido: {model_id}.")

    return apply_lamp_fixture(result, parameters)
