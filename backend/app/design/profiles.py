from __future__ import annotations

from collections.abc import Callable


def vase_profile(shape: str, height: float, bottom_radius: float, top_radius: float) -> list[tuple[float, float]]:
    shape = shape.lower()
    if shape == "escandinavo":
        return [(0, bottom_radius), (height * 0.30, bottom_radius * 0.86), (height * 0.72, bottom_radius * 0.58), (height * 0.90, top_radius), (height, top_radius * 1.02)]
    if shape == "organico":
        return [(0, bottom_radius * 0.78), (height * 0.18, bottom_radius), (height * 0.48, top_radius * 1.12), (height * 0.76, top_radius * 0.82), (height, top_radius)]
    if shape == "moderno":
        return [(0, bottom_radius), (height * 0.12, bottom_radius * 0.88), (height * 0.58, top_radius * 1.25), (height * 0.84, top_radius), (height, top_radius * 0.96)]
    if shape == "geometrico":
        return [(0, bottom_radius), (height * 0.45, top_radius * 0.78), (height * 0.82, top_radius * 1.10), (height, top_radius)]
    if shape == "cachepot":
        return [(0, bottom_radius * 0.72), (height * 0.10, bottom_radius * 0.92), (height * 0.76, top_radius * 0.92), (height * 0.90, top_radius), (height, top_radius * 1.05)]
    if shape == "minimalista":
        return [(0, bottom_radius), (height * 0.70, bottom_radius * 0.72), (height * 0.88, top_radius), (height, top_radius)]
    return [(0, bottom_radius), (height * 0.22, (bottom_radius + top_radius) * 0.48), (height * 0.70, top_radius * 0.92), (height, top_radius)]


def lamp_profile(shape: str, height: float, bottom_radius: float, top_radius: float) -> list[tuple[float, float]]:
    shape = shape.lower()
    if shape == "gota":
        return [(0, bottom_radius * 0.45), (height * 0.22, bottom_radius * 0.78), (height * 0.58, bottom_radius), (height * 0.84, top_radius * 0.58), (height, top_radius * 0.28)]
    if shape == "tulipa":
        return [(0, bottom_radius * 0.48), (height * 0.18, bottom_radius * 0.72), (height * 0.76, bottom_radius), (height * 0.92, top_radius), (height, top_radius * 1.12)]
    if shape == "ampulheta":
        return [(0, bottom_radius), (height * 0.24, bottom_radius * 0.52), (height * 0.50, bottom_radius * 0.38), (height * 0.76, bottom_radius * 0.52), (height, top_radius)]
    if shape == "organico":
        return [(0, bottom_radius * 0.55), (height * 0.18, bottom_radius * 0.92), (height * 0.42, bottom_radius * 1.10), (height * 0.72, bottom_radius * 0.82), (height, top_radius * 0.72)]
    if shape == "escandinavo":
        return [(0, bottom_radius * 0.52), (height * 0.16, bottom_radius * 0.72), (height * 0.76, top_radius * 1.10), (height, top_radius)]
    if shape == "petalas":
        return [(0, bottom_radius * 0.46), (height * 0.28, bottom_radius * 0.88), (height * 0.70, bottom_radius), (height * 0.88, top_radius), (height, top_radius * 1.08)]
    if shape == "costelas":
        return [(0, bottom_radius * 0.50), (height * 0.20, bottom_radius * 0.78), (height * 0.78, top_radius), (height, top_radius * 0.92)]
    if shape == "rattan":
        return [(0, bottom_radius * 0.45), (height * 0.18, bottom_radius * 0.68), (height * 0.55, top_radius), (height * 0.82, top_radius * 0.92), (height, top_radius * 0.80)]
    if shape == "croche":
        return [(0, bottom_radius * 0.48), (height * 0.20, bottom_radius * 0.72), (height * 0.64, top_radius * 1.08), (height * 0.88, top_radius), (height, top_radius * 1.12)]
    return [(0, bottom_radius * 0.50), (height * 0.30, bottom_radius * 0.82), (height * 0.72, top_radius), (height, top_radius)]


VASE_PROFILE: Callable[[str, float, float, float], list[tuple[float, float]]] = vase_profile
LAMP_PROFILE: Callable[[str, float, float, float], list[tuple[float, float]]] = lamp_profile
