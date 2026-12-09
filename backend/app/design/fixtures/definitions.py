from dataclasses import dataclass


@dataclass(frozen=True)
class FixtureSpec:
    id: str
    label: str
    category: str


FIXTURE_SPECS = (
    FixtureSpec("e27_direct", "Soquete E27 Direto", "direct"),
    FixtureSpec("e14_direct", "Soquete E14 Direto", "direct"),
    FixtureSpec("traditional_cross", "Cruzeta Tradicional", "cross"),
    FixtureSpec("reinforced_cross", "Cruzeta Reforçada", "cross"),
    FixtureSpec("custom", "Personalizado", "custom"),
)

FIXTURE_BY_ID = {fixture.id: fixture for fixture in FIXTURE_SPECS}
