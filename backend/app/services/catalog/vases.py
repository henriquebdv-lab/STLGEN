from app.schemas.catalog import ModelSpec, choice, integer, number

DIMENSIONS = (
    number("height", "Altura", 120, 40, 240),
    number("topDiameter", "Diâmetro superior", 82, 30, 180),
    number("bottomDiameter", "Diâmetro inferior", 64, 30, 180),
    number("wallThickness", "Espessura", 2, 0.8, 8, 0.2),
    number("rounding", "Arredondamento", 1.5, 0, 8, 0.5),
)
FACETED = DIMENSIONS + (integer("faces", "Faces", 8, 4, 32),)

DESIGN_FIELDS = (
    choice("shape", "Forma", "escandinavo", ("escandinavo", "organico", "moderno", "geometrico", "cachepot", "minimalista")),
    choice("texture", "Textura", "fibra_natural", ("croche", "macrame", "trico", "rattan", "cestaria", "fibra_natural")),
    choice("pattern", "Padrão", "ondas", ("voronoi", "colmeia", "ondas", "escamas", "hexagonal", "losangos")),
    choice("style", "Estilo", "escandinavo", ("moderno", "escandinavo", "industrial", "minimalista", "organico")),
)

MODELS = (
    ModelSpec("vase.cylindrical", "vases", "Vasos", "Escandinavo", "Vaso escandinavo com perfil spline e borda suave.", DIMENSIONS + DESIGN_FIELDS),
    ModelSpec("vase.conical", "vases", "Vasos", "Moderno", "Vaso moderno com transição larga e perfil controlado.", DIMENSIONS + DESIGN_FIELDS),
    ModelSpec("vase.hexagonal", "vases", "Vasos", "Geométrico", "Vaso geométrico inspirado em fachadas facetadas.", DIMENSIONS + DESIGN_FIELDS),
    ModelSpec("vase.octagonal", "vases", "Vasos", "Geométrico octogonal", "Vaso com silhueta de oito faces e perfil composto.", DIMENSIONS + DESIGN_FIELDS),
    ModelSpec("vase.spiral", "vases", "Vasos", "Orgânico espiral", "Vaso orgânico com torção contínua e curvas compostas.", FACETED + (number("twist", "Torção", 360, 45, 720, 15, "graus"),) + DESIGN_FIELDS),
    ModelSpec("vase.faceted", "vases", "Vasos", "Facetado decorativo", "Vaso facetado com bordas controladas e perfil elegante.", FACETED + DESIGN_FIELDS),
    ModelSpec("vase.low_poly", "vases", "Vasos", "Low poly decorativo", "Vaso low poly convertido em silhueta comercial segmentada.", FACETED + DESIGN_FIELDS),
    ModelSpec("vase.cachepot", "vases", "Vasos", "Cachepô Decorativo", "Cachepô com pé estreito, ombros largos e boca arredondada.", DIMENSIONS + DESIGN_FIELDS),
)


def generate(model_id: str, parameters: dict[str, float | int | str]):
    from app.cadquery.generators.vases import generate as generate_vase

    return generate_vase(model_id, parameters)
