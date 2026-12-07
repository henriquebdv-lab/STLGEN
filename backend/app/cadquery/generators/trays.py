from __future__ import annotations

from typing import Any

import cadquery as cq

from app.cadquery.shared.geometry import make_rounded_tray


def generate(model_id: str, parameters: dict[str, Any]) -> cq.Workplane:
    if model_id != "tray.service":
        raise ValueError(f"Modelo de bandeja desconhecido: {model_id}.")
    tray = make_rounded_tray(
        width=float(parameters["width"]),
        depth=float(parameters["depth"]),
        height=float(parameters["height"]),
        wall_thickness=float(parameters["wallThickness"]),
        corner_radius=float(parameters["cornerRadius"]),
    )
    if parameters["handles"] == "yes":
        width = float(parameters["width"])
        height = float(parameters["height"])
        wall = float(parameters["wallThickness"])
        for side in (-1, 1):
            handle_opening = (
                cq.Workplane("YZ")
                .center(0, height * 0.68)
                .slot2D(width * 0.16, wall * 2.5)
                .extrude(wall * 2, both=True)
                .translate((side * (width / 2 - wall / 2), 0, 0))
            )
            tray = tray.cut(handle_opening)
    return tray
