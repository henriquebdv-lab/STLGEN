from app.schemas.catalog import ModelSpec, integer, number

COMMON = (
    number("height", "Altura", 150, 50, 240),
    number("diameter", "Diâmetro", 100, 40, 180),
    number("wallThickness", "Espessura", 1.6, 0.8, 5, 0.2),
)
PATTERN_FIELDS = (
    number("openingSize", "Abertura", 7, 2, 18, 0.5),
    integer("columns", "Repetições ao redor", 18, 6, 40),
    integer("rows", "Repetições na altura", 8, 2, 24),
)
MODELS = (
    ModelSpec("lamp.cylindrical", "lamps", "Abajures", "Cilíndrico", "Cúpula cilíndrica oca com parede imprimível.", COMMON),
    ModelSpec("lamp.spiral", "lamps", "Abajures", "Espiral", "Cúpula poligonal com torção contínua.", COMMON + (integer("faces", "Faces", 10, 5, 24), number("twist", "Torção", 240, 45, 720, 15, "graus"))),
    ModelSpec("lamp.perforated", "lamps", "Abajures", "Vazado", "Cúpula com perfurações passantes distribuídas radialmente.", COMMON + PATTERN_FIELDS),
    ModelSpec("lamp.geometric", "lamps", "Abajures", "Geométrico", "Cúpula com perfurações circulares alternadas em padrão geométrico.", COMMON + PATTERN_FIELDS),
    ModelSpec("lamp.honeycomb", "lamps", "Abajures", "Colmeia", "Cúpula com aberturas hexagonais passantes.", COMMON + PATTERN_FIELDS),
)


def generate(model_id: str, parameters: dict[str, float | int | str]):
    from app.cadquery.generators.lamps import generate as generate_lamp

    return generate_lamp(model_id, parameters)
