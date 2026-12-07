from __future__ import annotations

from math import cos, radians, sin
from typing import Any

import cadquery as cq

from app.cadquery.shared.geometry import make_hollow_vessel, validate_solid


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
) -> cq.Workplane:
    shell = make_hollow_vessel(
        height=height,
        bottom_diameter=diameter,
        top_diameter=diameter,
        wall_thickness=wall,
        bottom_thickness=max(wall, 2.4),
    )
    radius = diameter / 2 - wall / 2
    cutters: list[cq.Shape] = []
    for row in range(rows):
        z = height * (row + 1) / (rows + 1)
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
    if model_id == "lamp.cylindrical":
        return make_hollow_vessel(
            height=height,
            bottom_diameter=diameter,
            top_diameter=diameter,
            wall_thickness=wall,
            bottom_thickness=max(wall, 2.4),
        )
    if model_id == "lamp.spiral":
        return make_hollow_vessel(
            height=height,
            bottom_diameter=diameter,
            top_diameter=diameter,
            wall_thickness=wall,
            sides=int(parameters["faces"]),
            twist_degrees=float(parameters["twist"]),
            bottom_thickness=max(wall, 2.4),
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
        )
    raise ValueError(f"Modelo de abajur desconhecido: {model_id}.")
