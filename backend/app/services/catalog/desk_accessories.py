from app.schemas.catalog import ModelSpec, integer, number

PEN_HOLDER = (
    number("height", "Altura", 110, 40, 220),
    number("diameter", "Diâmetro", 80, 35, 160),
    number("wallThickness", "Espessura", 2, 0.8, 6, 0.2),
)
RECTANGULAR = (
    number("width", "Largura", 180, 60, 260),
    number("depth", "Profundidade", 120, 50, 220),
    number("height", "Altura", 55, 20, 120),
    number("wallThickness", "Espessura", 2, 0.8, 6, 0.2),
    number("cornerRadius", "Raio dos cantos", 8, 0, 30, 1),
    integer("columns", "Divisões longitudinais", 3, 1, 8),
    integer("rows", "Divisões transversais", 2, 1, 6),
)
MODELS = (
    ModelSpec("desk_accessory.pen_holder", "desk_accessories", "Porta objetos", "Porta canetas", "Recipiente cilíndrico oco para canetas e ferramentas.", PEN_HOLDER),
    ModelSpec("desk_accessory.desk_organizer", "desk_accessories", "Porta objetos", "Organizador de mesa", "Bandeja com células configuráveis para objetos de escritório.", RECTANGULAR),
    ModelSpec("desk_accessory.phone_stand", "desk_accessories", "Porta objetos", "Porta celular", "Suporte inclinado com base e batente frontal.", (
        number("width", "Largura", 90, 50, 180),
        number("depth", "Profundidade", 105, 50, 180),
        number("height", "Altura do encosto", 110, 45, 180),
        number("wallThickness", "Espessura", 5, 2, 12, 0.5),
        number("angle", "Inclinação", 65, 15, 80, 1, "graus"),
        number("slotWidth", "Largura da passagem", 18, 8, 40, 1),
    )),
    ModelSpec("desk_accessory.remote_holder", "desk_accessories", "Porta objetos", "Porta controle", "Organizador com compartimentos alinhados para controles remotos.", RECTANGULAR),
)


def generate(model_id: str, parameters: dict[str, float | int | str]):
    from app.cadquery.generators.desk_accessories import generate as generate_accessory

    return generate_accessory(model_id, parameters)
