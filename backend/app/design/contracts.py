from dataclasses import dataclass


@dataclass(frozen=True)
class ComposedDesign:
    shape: str
    texture: str | None
    pattern: str | None
    style: str


VALID_SHAPES = {"gota", "tulipa", "ampulheta", "organico", "escandinavo", "geometrico", "moderno", "minimalista", "cachepot", "petalas", "costelas", "rattan", "croche"}
VALID_TEXTURES = {"croche", "macrame", "trico", "rattan", "cestaria", "fibra_natural"}
VALID_PATTERNS = {"voronoi", "colmeia", "ondas", "escamas", "hexagonal", "losangos"}
VALID_STYLES = {"moderno", "escandinavo", "industrial", "minimalista", "organico"}


class DesignContractError(ValueError):
    pass


def validate_composed_design(shape: str, texture: str | None, pattern: str | None, style: str) -> ComposedDesign:
    normalized_shape = shape.lower().strip()
    normalized_texture = texture.lower().strip() if texture else None
    normalized_pattern = pattern.lower().strip() if pattern else None
    normalized_style = style.lower().strip()

    if normalized_shape not in VALID_SHAPES:
        raise DesignContractError("Forma de design inválida.")
    if normalized_texture is not None and normalized_texture not in VALID_TEXTURES:
        raise DesignContractError("Textura de design inválida.")
    if normalized_pattern is not None and normalized_pattern not in VALID_PATTERNS:
        raise DesignContractError("Padrão de design inválido.")
    if normalized_style not in VALID_STYLES:
        raise DesignContractError("Estilo de design inválido.")

    return ComposedDesign(normalized_shape, normalized_texture, normalized_pattern, normalized_style)
