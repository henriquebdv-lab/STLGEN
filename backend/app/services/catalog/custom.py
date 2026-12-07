from __future__ import annotations

from app.schemas.catalog import ModelSpec, choice, number, text


SVG_DEFAULT = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">'
    '<polygon points="50,4 61,36 96,37 68,58 78,92 50,72 22,92 32,58 4,37 39,36"/>'
    "</svg>"
)
MODELS = (
    ModelSpec(
        "custom.svg_extrusion",
        "custom",
        "Custom",
        "Extrusão SVG",
        "Extruda contornos vetoriais SVG fechados em uma peça imprimível.",
        (
            text("svgMarkup", "Marcação SVG", SVG_DEFAULT, 12_000),
            number("width", "Largura final", 100, 10, 250),
            number("thickness", "Espessura de extrusão", 3, 0.8, 30, 0.2),
        ),
    ),
    ModelSpec(
        "custom.text_3d",
        "custom",
        "Custom",
        "Texto 3D",
        "Gera texto sólido extrudado com fonte selecionável.",
        (
            text("text", "Texto", "HBDV", 48),
            number("fontSize", "Tamanho da fonte", 40, 8, 120, 1),
            number("thickness", "Espessura de extrusão", 5, 0.8, 30, 0.2),
            choice("font", "Fonte", "Arial", ("Arial", "Liberation Sans")),
        ),
    ),
)


def generate(model_id: str, parameters: dict[str, float | int | str]):
    from app.cadquery.generators.custom import generate as generate_custom

    return generate_custom(model_id, parameters)
