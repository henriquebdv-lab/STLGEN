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
FIXTURE_FIELDS = (
    choice("fixtureType", "Sistema de Fixação", "e27_direct", ("e27_direct", "e14_direct", "traditional_cross", "reinforced_cross", "custom")),
    number("fixtureSocketDiameter", "Diâmetro do soquete", 41, 20, 70, 1, "mm"),
    number("fixtureMountHeight", "Altura da fixação", 18, 8, 60, 1, "mm"),
    number("fixtureClearance", "Folga do encaixe", 0.8, 0.2, 3, 0.1, "mm"),
    number("fixtureWallThickness", "Espessura da fixação", 2, 1, 6, 0.2, "mm"),
    integer("crossArmCount", "Braços da cruzeta", 4, 3, 8),
    number("crossArmWidth", "Largura dos braços", 12, 4, 30, 1, "mm"),
    number("crossArmThickness", "Espessura dos braços", 2.5, 1, 8, 0.5, "mm"),
    number("crossCenterDiameter", "Diâmetro central", 35, 12, 80, 1, "mm"),
)
MODELS = (
    ModelSpec("lamp.cylindrical", "lamps", "Abajures", "Gota escandinava", "Abajur de perfil Gota com centro largo e transições suaves.", COMMON + DESIGN_FIELDS + FIXTURE_FIELDS),
    ModelSpec("lamp.spiral", "lamps", "Abajures", "Tulipa orgânica", "Abajur com silhueta Tulipa e torção suave entre seções.", COMMON + (integer("faces", "Faces", 10, 5, 24), number("twist", "Torção", 240, 45, 720, 15, "graus")) + DESIGN_FIELDS + FIXTURE_FIELDS),
    ModelSpec("lamp.perforated", "lamps", "Abajures", "Ampulheta vazada", "Abajur Ampulheta com perfurações passantes distribuídas radialmente.", COMMON + PATTERN_FIELDS + DESIGN_FIELDS + FIXTURE_FIELDS),
    ModelSpec("lamp.geometric", "lamps", "Abajures", "Orgânico geométrico", "Abajur orgânico com perfurações alternadas e linguagem decorativa.", COMMON + PATTERN_FIELDS + DESIGN_FIELDS + FIXTURE_FIELDS),
    ModelSpec("lamp.honeycomb", "lamps", "Abajures", "Costelas colmeia", "Abajur com nervuras e aberturas hexagonais inspiradas em colmeia.", COMMON + PATTERN_FIELDS + DESIGN_FIELDS + FIXTURE_FIELDS),
)


def generate(model_id: str, parameters: dict[str, float | int | str]):
    from app.cadquery.generators.lamps import generate as generate_lamp

    return generate_lamp(model_id, parameters)
