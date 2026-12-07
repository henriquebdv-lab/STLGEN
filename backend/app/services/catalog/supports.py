from app.schemas.catalog import ModelSpec, number

COMMON = (
    number("width", "Largura", 110, 50, 240),
    number("depth", "Profundidade", 110, 50, 240),
    number("height", "Altura", 95, 35, 220),
    number("thickness", "Espessura", 5, 2, 15, 0.5),
    number("angle", "Inclinação", 65, 15, 80, 1, "graus"),
    number("slotWidth", "Largura da passagem", 18, 8, 60, 1),
)
MODELS = (
    ModelSpec("support.phone", "supports", "Suportes", "Suporte para celular", "Suporte inclinado com batente frontal e passagem para cabo.", COMMON),
    ModelSpec("support.tablet", "supports", "Suportes", "Suporte para tablet", "Suporte largo e inclinado para tablet com passagem para cabo.", COMMON),
    ModelSpec("support.headphone", "supports", "Suportes", "Suporte para headset", "Base estável, coluna e arco superior para apoiar um headset.", (
        number("width", "Largura", 120, 70, 220),
        number("depth", "Profundidade", 120, 60, 200),
        number("height", "Altura", 240, 100, 300),
        number("thickness", "Espessura", 6, 2, 15, 0.5),
        number("angle", "Inclinação", 65, 15, 80, 1, "graus"),
        number("slotWidth", "Largura da passagem", 18, 8, 60, 1),
    )),
)


def generate(model_id: str, parameters: dict[str, float | int | str]):
    from app.cadquery.generators.supports import generate as generate_support

    return generate_support(model_id, parameters)
