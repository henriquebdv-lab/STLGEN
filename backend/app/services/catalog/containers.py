from app.schemas.catalog import ModelSpec, number

COMMON = (
    number("height", "Altura do pote", 90, 35, 200),
    number("diameter", "Diâmetro", 80, 35, 180),
    number("wallThickness", "Espessura", 2, 0.8, 6, 0.2),
    number("threadPitch", "Passo da rosca", 3, 1.5, 6, 0.25),
    number("threadDepth", "Profundidade da rosca", 0.8, 0.3, 1.6, 0.1),
    number("clearance", "Folga de encaixe", 0.35, 0.1, 0.8, 0.05),
)
MODELS = (
    ModelSpec("container.simple_lid", "containers", "Potes", "Tampa simples", "Pote cilíndrico com tampa de encaixe livre.", COMMON),
    ModelSpec("container.snap_lid", "containers", "Potes", "Tampa de encaixe", "Pote com ressalto e lábio de retenção para tampa por pressão.", COMMON),
    ModelSpec("container.threaded_lid", "containers", "Potes", "Tampa rosqueada", "Pote com rosca helicoidal real no corpo e na tampa.", COMMON),
)


def generate(model_id: str, parameters: dict[str, float | int | str]):
    from app.cadquery.generators.containers import generate as generate_container

    return generate_container(model_id, parameters)
