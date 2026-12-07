from __future__ import annotations

from typing import Any

import cadquery as cq

from app.cadquery.shared.geometry import make_phone_stand


def generate(model_id: str, parameters: dict[str, Any]) -> cq.Workplane:
    width = float(parameters["width"])
    depth = float(parameters["depth"])
    height = float(parameters["height"])
    thickness = float(parameters["thickness"])
    if model_id == "support.phone":
        return make_phone_stand(
            width=width,
            depth=depth,
            height=height,
            thickness=thickness,
            angle=float(parameters["angle"]),
            slot_width=float(parameters["slotWidth"]),
        )
    if model_id == "support.tablet":
        return make_phone_stand(
            width=width,
            depth=depth,
            height=height,
            thickness=thickness,
            angle=float(parameters["angle"]),
            slot_width=float(parameters["slotWidth"]),
        )
    if model_id == "support.headphone":
        base = cq.Workplane("XY").box(
            width, depth, thickness, centered=(True, True, False)
        )
        column = (
            cq.Workplane("XY")
            .circle(width * 0.12)
            .extrude(height - thickness)
            .translate((0, 0, thickness))
        )
        arch = (
            cq.Workplane("XY")
            .box(width * 0.72, depth * 0.7, thickness * 1.5, centered=(True, True, False))
            .edges("|Z")
            .fillet(min(width * 0.12, depth * 0.2))
            .translate((0, 0, height - thickness * 1.5))
        )
        return base.union(column).union(arch)
    raise ValueError(f"Modelo de suporte desconhecido: {model_id}.")
