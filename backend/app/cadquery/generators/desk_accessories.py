from __future__ import annotations

from typing import Any

import cadquery as cq

from app.cadquery.shared.geometry import (
    add_rectangular_dividers,
    make_hollow_vessel,
    make_phone_stand,
    make_rounded_tray,
)


def generate(model_id: str, parameters: dict[str, Any]) -> cq.Workplane:
    if model_id == "desk_accessory.pen_holder":
        return make_hollow_vessel(
            height=float(parameters["height"]),
            bottom_diameter=float(parameters["diameter"]),
            top_diameter=float(parameters["diameter"]),
            wall_thickness=float(parameters["wallThickness"]),
        )
    if model_id in {"desk_accessory.desk_organizer", "desk_accessory.remote_holder"}:
        width = float(parameters["width"])
        depth = float(parameters["depth"])
        height = float(parameters["height"])
        wall = float(parameters["wallThickness"])
        result = make_rounded_tray(
            width=width,
            depth=depth,
            height=height,
            wall_thickness=wall,
            corner_radius=float(parameters["cornerRadius"]),
        )
        return add_rectangular_dividers(
            result,
            width=width,
            depth=depth,
            height=height - wall,
            wall=wall,
            columns=int(parameters["columns"]),
            rows=1 if model_id.endswith("remote_holder") else int(parameters["rows"]),
        )
    if model_id == "desk_accessory.phone_stand":
        return make_phone_stand(
            width=float(parameters["width"]),
            depth=float(parameters["depth"]),
            height=float(parameters["height"]),
            thickness=float(parameters["wallThickness"]),
            angle=float(parameters["angle"]),
            slot_width=float(parameters["slotWidth"]),
        )
    raise ValueError(f"Modelo de acessório desconhecido: {model_id}.")
