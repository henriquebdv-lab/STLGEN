from app.schemas.catalog import ModelSpec, integer, number

FIELDS = (
    number("width", "Largura", 210, 60, 280),
    number("depth", "Profundidade", 150, 50, 240),
    number("height", "Altura", 45, 15, 100),
    number("wallThickness", "Espessura", 2, 0.8, 6, 0.2),
    number("cornerRadius", "Raio dos cantos", 8, 0, 35, 1),
    integer("columns", "Colunas", 3, 1, 8),
    integer("rows", "Linhas", 2, 1, 6),
)
MODELS = (
    ModelSpec("organizer.modular", "organizers", "Organizadores", "Organizador modular", "Organizador de bancada com células dimensionáveis e paredes internas.", FIELDS),
)


def generate(model_id: str, parameters: dict[str, float | int | str]):
    from app.cadquery.generators.organizers import generate as generate_organizer

    return generate_organizer(model_id, parameters)
