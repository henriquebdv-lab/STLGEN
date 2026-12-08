from dataclasses import dataclass


@dataclass(frozen=True)
class DesignEntity:
    id: str
    label: str


SHAPES = (
    DesignEntity("gota", "Gota"),
    DesignEntity("tulipa", "Tulipa"),
    DesignEntity("ampulheta", "Ampulheta"),
    DesignEntity("organico", "Orgânico"),
    DesignEntity("escandinavo", "Escandinavo"),
    DesignEntity("geometrico", "Geométrico"),
    DesignEntity("moderno", "Moderno"),
    DesignEntity("minimalista", "Minimalista"),
    DesignEntity("cachepot", "Cachepô Decorativo"),
)

TEXTURES = (
    DesignEntity("croche", "Crochê"),
    DesignEntity("macrame", "Macramê"),
    DesignEntity("trico", "Tricô"),
    DesignEntity("rattan", "Rattan"),
    DesignEntity("cestaria", "Cestaria"),
    DesignEntity("fibra_natural", "Fibra Natural"),
)

PATTERNS = (
    DesignEntity("voronoi", "Voronoi"),
    DesignEntity("colmeia", "Colmeia"),
    DesignEntity("ondas", "Ondas"),
    DesignEntity("escamas", "Escamas"),
    DesignEntity("hexagonal", "Hexagonal"),
    DesignEntity("losangos", "Losangos"),
)

STYLES = (
    DesignEntity("moderno", "Moderno"),
    DesignEntity("escandinavo", "Escandinavo"),
    DesignEntity("industrial", "Industrial"),
    DesignEntity("minimalista", "Minimalista"),
    DesignEntity("organico", "Orgânico"),
)


def public_entities(entities: tuple[DesignEntity, ...]) -> list[dict[str, str]]:
    return [{"id": entity.id, "label": entity.label} for entity in entities]
