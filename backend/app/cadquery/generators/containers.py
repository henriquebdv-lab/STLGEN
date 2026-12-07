from __future__ import annotations

from typing import Any

import cadquery as cq

from app.cadquery.shared.geometry import make_threaded_jar


MODEL_STYLES = {
    "container.simple_lid": "simple",
    "container.snap_lid": "snap",
    "container.threaded_lid": "threaded",
}


def generate(model_id: str, parameters: dict[str, Any]) -> cq.Workplane:
    try:
        style = MODEL_STYLES[model_id]
    except KeyError as error:
        raise ValueError(f"Modelo de pote desconhecido: {model_id}.") from error
    return make_threaded_jar(
        height=float(parameters["height"]),
        diameter=float(parameters["diameter"]),
        wall_thickness=float(parameters["wallThickness"]),
        pitch=float(parameters["threadPitch"]),
        thread_depth=float(parameters["threadDepth"]),
        clearance=float(parameters["clearance"]),
        lid_style=style,
    )
