from dataclasses import dataclass


@dataclass(frozen=True)
class ResolutionProfile:
    id: str
    label: str
    segments: int
    linear_tolerance: float
    angular_tolerance: float


RESOLUTION_PROFILES = (
    ResolutionProfile("very_low", "Muito Baixa", 16, 1.20, 0.35),
    ResolutionProfile("low", "Baixa", 32, 0.80, 0.28),
    ResolutionProfile("medium", "Média", 64, 0.50, 0.20),
    ResolutionProfile("high", "Alta", 128, 0.25, 0.12),
    ResolutionProfile("very_high", "Muito Alta", 256, 0.12, 0.06),
)

PROFILE_BY_ID = {profile.id: profile for profile in RESOLUTION_PROFILES}


class ResolutionError(ValueError):
    pass


def resolve_segments(value: int | str | None, default: int = 64) -> int:
    if value is None:
        return default
    if isinstance(value, str):
        profile = PROFILE_BY_ID.get(value.strip().lower())
        if profile:
            return profile.segments
    if isinstance(value, bool):
        raise ResolutionError("A resolução deve ser um número inteiro.")
    try:
        segments = int(value)
    except (TypeError, ValueError) as error:
        raise ResolutionError("A resolução deve ser um número inteiro válido.") from error
    if segments not in (16, 32, 64, 128, 256, 512):
        raise ResolutionError("Use uma resolução: 16, 32, 64, 128, 256 ou 512.")
    return segments


def resolve_profile(value: int | str | None, default: str = "medium") -> ResolutionProfile:
    if isinstance(value, str):
        profile = PROFILE_BY_ID.get(value.strip().lower())
        if profile:
            return profile
    segments = resolve_segments(value, PROFILE_BY_ID[default].segments)
    for profile in RESOLUTION_PROFILES:
        if profile.segments == segments:
            return profile
    if segments == 512:
        return ResolutionProfile("very_high", "Muito Alta", 512, 0.08, 0.04)
    raise ResolutionError("Resolução não suportada.")


def performance_warning(profile: ResolutionProfile) -> str | None:
    if profile.segments >= 256:
        return "Alta resolução pode aumentar significativamente o tempo de geração e memória usada."
    return None
