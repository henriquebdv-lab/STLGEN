from app.schemas.catalog import ModelSpec, choice, integer, number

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
DESIGN_FIELDS = (
    choice("shape", "Forma", "gota", ("gota", "tulipa", "ampulheta", "organico", "escandinavo", "petalas", "costelas", "rattan", "croche")),
    choice("texture", "Textura", "rattan", ("croche", "macrame", "trico", "rattan", "cestaria", "fibra_natural")),
    choice("pattern", "Padrão", "hexagonal", ("voronoi", "colmeia", "ondas", "escamas", "hexagonal", "losangos")),
    choice("style", "Estilo", "escandinavo", ("moderno", "escandinavo", "industrial", "minimalista", "organico")),
)
MODELS = (
    ModelSpec("lamp.cylindrical", "lamps", "Abajures", "Gota escandinava", "Abajur de perfil Gota com centro largo e transições suaves.", COMMON + DESIGN_FIELDS),
    ModelSpec("lamp.spiral", "lamps", "Abajures", "Tulipa orgânica", "Abajur com silhueta Tulipa e torção suave entre seções.", COMMON + (integer("faces", "Faces", 10, 5, 24), number("twist", "Torção", 240, 45, 720, 15, "graus")) + DESIGN_FIELDS),
    ModelSpec("lamp.perforated", "lamps", "Abajures", "Ampulheta vazada", "Abajur Ampulheta com perfurações passantes distribuídas radialmente.", COMMON + PATTERN_FIELDS + DESIGN_FIELDS),
    ModelSpec("lamp.geometric", "lamps", "Abajures", "Orgânico geométrico", "Abajur orgânico com perfurações alternadas e linguagem decorativa.", COMMON + PATTERN_FIELDS + DESIGN_FIELDS),
    ModelSpec("lamp.honeycomb", "lamps", "Abajures", "Costelas colmeia", "Abajur com nervuras e aberturas hexagonais inspiradas em colmeia.", COMMON + PATTERN_FIELDS + DESIGN_FIELDS),
)


def generate(model_id: str, parameters: dict[str, float | int | str]):
    from app.cadquery.generators.lamps import generate as generate_lamp

    return generate_lamp(model_id, parameters)
