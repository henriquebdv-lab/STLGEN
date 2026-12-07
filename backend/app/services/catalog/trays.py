from app.schemas.catalog import ModelSpec, choice, number

FIELDS = (
    number("width", "Largura", 180, 60, 280),
    number("depth", "Profundidade", 120, 50, 240),
    number("height", "Altura da borda", 28, 12, 70),
    number("wallThickness", "Espessura", 2, 0.8, 6, 0.2),
    number("cornerRadius", "Raio dos cantos", 10, 0, 40, 1),
    choice("handles", "Pegadores", "no", ("no", "yes")),
)
MODELS = (
    ModelSpec("tray.service", "trays", "Bandejas", "Bandeja organizadora", "Bandeja retangular de base sólida com cantos arredondados e bordas elevadas.", FIELDS),
)


def generate(model_id: str, parameters: dict[str, float | int | str]):
    from app.cadquery.generators.trays import generate as generate_tray

    return generate_tray(model_id, parameters)
