from __future__ import annotations

from math import cos, radians, sin
from typing import Any

import cadquery as cq

from app.cadquery.shared.geometry import make_profiled_vessel, validate_solid
from app.design.contracts import validate_composed_design
from app.design.profiles import LAMP_PROFILE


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
) -> cq.Workplane:
    sections = LAMP_PROFILE(shape, height, diameter / 2, diameter * 0.58)
    shell = make_profiled_vessel(
        height=height,
        wall_thickness=wall,
        sides=32,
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

    if model_id in {"lamp.cylindrical", "lamp.spiral"}:
        sides = int(parameters.get("faces", 32))
        if model_id == "lamp.spiral":
            twist = float(parameters.get("twist", 240))
            sides = max(12, min(32, int(twist / 20)))
        return make_profiled_vessel(
            height=height,
            wall_thickness=wall,
            sides=sides,
            base_thickness=max(wall, 2.4),
            outer_sections=outer_sections,
        )
    if model_id == "lamp.perforated":
        return _perforated_shell(
            height=height,
            diameter=diameter,
            wall=wall,
            hole_diameter=float(parameters["openingSize"]),
            columns=int(parameters["columns"]),
            rows=int(parameters["rows"]),
            hexagonal=False,
            geometric=True,
            shape=shape,
        )
    if model_id == "lamp.geometric":
        return _perforated_shell(
            height=height,
            diameter=diameter,
            wall=wall,
            hole_diameter=float(parameters["openingSize"]),
            columns=int(parameters["columns"]),
            rows=int(parameters["rows"]),
            hexagonal=False,
            shape=shape,
        )
    if model_id == "lamp.honeycomb":
        return _perforated_shell(
            height=height,
            diameter=diameter,
            wall=wall,
            hole_diameter=float(parameters["openingSize"]),
            columns=int(parameters["columns"]),
            rows=int(parameters["rows"]),
            hexagonal=True,
            shape=shape,
        )
    raise ValueError(f"Modelo de abajur desconhecido: {model_id}.")
