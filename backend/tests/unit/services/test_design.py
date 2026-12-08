from app.design.contracts import (
    DesignContractError,
    validate_composed_design,
)
from app.design.entities import PATTERNS, SHAPES, STYLES, TEXTURES
from app.design.profiles import LAMP_PROFILE, VASE_PROFILE


def test_design_entities_contain_commercial_libraries():
    assert {entity.id for entity in SHAPES} >= {"gota", "tulipa", "ampulheta", "organico", "escandinavo", "geometrico"}
    assert {entity.id for entity in TEXTURES} == {"croche", "macrame", "trico", "rattan", "cestaria", "fibra_natural"}
    assert {entity.id for entity in PATTERNS} == {"voronoi", "colmeia", "ondas", "escamas", "hexagonal", "losangos"}
    assert {entity.id for entity in STYLES} == {"moderno", "escandinavo", "industrial", "minimalista", "organico"}


def test_composed_design_contract_is_validated():
    design = validate_composed_design("gota", "rattan", "hexagonal", "escandinavo")
    assert design.shape == "gota"
    assert design.texture == "rattan"
    assert design.pattern == "hexagonal"

    try:
        validate_composed_design("cilindro", "rattan", None, "escandinavo")
        assert False, "Forma inválida deveria ser rejeitada"
    except DesignContractError:
        pass


def test_lamp_profiles_are_independent_from_textures():
    for shape in ("gota", "tulipa", "ampulheta", "organico", "escandinavo", "petalas", "costelas", "rattan", "croche"):
        profile = LAMP_PROFILE(shape, 150, 50, 58)
        assert len(profile) >= 4
        assert profile[0][0] == 0
        assert profile[-1][0] == 150


def test_vase_profiles_cover_commercial_silhouettes():
    for shape in ("escandinavo", "organico", "moderno", "geometrico", "cachepot", "minimalista"):
        profile = VASE_PROFILE(shape, 120, 32, 41)
        assert profile[0][0] == 0
        assert profile[-1][0] == 120
        assert all(radius > 0 for _, radius in profile)
