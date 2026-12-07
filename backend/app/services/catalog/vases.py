from app.schemas.catalog import ModelSpec, integer, number

DIMENSIONS = (
    number("height", "Altura", 120, 40, 240),
    number("topDiameter", "Diâmetro superior", 82, 30, 180),
    number("bottomDiameter", "Diâmetro inferior", 64, 30, 180),
    number("wallThickness", "Espessura", 2, 0.8, 8, 0.2),
    number("rounding", "Arredondamento", 1.5, 0, 8, 0.5),
)
FACETED = DIMENSIONS + (integer("faces", "Faces", 8, 4, 32),)

MODELS = (
    ModelSpec("vase.cylindrical", "vases", "Vasos", "Cilíndrico", "Vaso cilíndrico oco com base plana.", DIMENSIONS),
    ModelSpec("vase.conical", "vases", "Vasos", "Cônico", "Vaso com paredes cônicas e base dimensionada independentemente.", DIMENSIONS),
    ModelSpec("vase.hexagonal", "vases", "Vasos", "Hexagonal", "Vaso de seis faces com interior oco.", DIMENSIONS),
    ModelSpec("vase.octagonal", "vases", "Vasos", "Octogonal", "Vaso de oito faces com interior oco.", DIMENSIONS),
    ModelSpec("vase.spiral", "vases", "Vasos", "Espiral", "Vaso facetado com torção contínua ao longo da altura.", FACETED + (number("twist", "Torção", 360, 45, 720, 15, "graus"),)),
    ModelSpec("vase.faceted", "vases", "Vasos", "Facetado", "Vaso poligonal com número de faces configurável.", FACETED),
    ModelSpec("vase.low_poly", "vases", "Vasos", "Low poly", "Vaso de baixa contagem de faces e perfil facetado.", FACETED),
    ModelSpec("vase.cachepot", "vases", "Vasos", "Cachepô", "Cachepô com pé estreito, corpo aberto e boca alargada.", DIMENSIONS),
)


def generate(model_id: str, parameters: dict[str, float | int | str]):
    from app.cadquery.generators.vases import generate as generate_vase

    return generate_vase(model_id, parameters)
