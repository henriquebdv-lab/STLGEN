import pytest

from app.cadquery.shared.geometry import export_stl_bytes, mesh_payload
from app.schemas.catalog import CatalogValidationError, validate_parameters
from app.services.catalog.registry import generate_model, get_model_spec, list_model_specs


def test_catalog_registers_all_product_categories_and_models():
    specs = list_model_specs()
    categories = {spec.category for spec in specs}
    assert categories == {
        "containers",
        "custom",
        "desk_accessories",
        "lamps",
        "organizers",
        "supports",
        "trays",
        "vases",
    }
    assert len(specs) == 27
    assert len([spec for spec in specs if spec.category == "vases"]) == 8
    assert len([spec for spec in specs if spec.category == "lamps"]) == 5
    assert len([spec for spec in specs if spec.category == "containers"]) == 3


@pytest.mark.parametrize(
    "model_id",
    [
        "vase.cylindrical",
        "vase.conical",
        "vase.hexagonal",
        "vase.octagonal",
        "vase.spiral",
        "vase.faceted",
        "vase.low_poly",
        "vase.cachepot",
        "lamp.cylindrical",
        "lamp.spiral",
        "lamp.perforated",
        "lamp.geometric",
        "lamp.honeycomb",
        "container.simple_lid",
        "container.snap_lid",
        "container.threaded_lid",
        "desk_accessory.pen_holder",
        "desk_accessory.desk_organizer",
        "desk_accessory.phone_stand",
        "desk_accessory.remote_holder",
        "organizer.modular",
        "tray.service",
        "support.phone",
        "support.tablet",
        "support.headphone",
        "custom.svg_extrusion",
        "custom.text_3d",
    ],
)
def test_every_catalog_model_generates_a_valid_mesh(model_id):
    spec, parameters, workplane = generate_model(model_id, {})

    assert spec.id == model_id
    assert parameters
    mesh = mesh_payload(workplane)
    assert mesh["volume_mm3"] > 0
    assert len(mesh["vertices"]) > 3
    assert len(mesh["triangles"]) > 1


@pytest.mark.parametrize(
    "model_id",
    [
        "vase.cylindrical",
        "vase.conical",
        "vase.hexagonal",
        "vase.octagonal",
        "vase.spiral",
        "vase.faceted",
        "vase.low_poly",
        "vase.cachepot",
        "lamp.cylindrical",
        "lamp.spiral",
        "lamp.perforated",
        "lamp.geometric",
        "lamp.honeycomb",
        "container.simple_lid",
        "container.snap_lid",
        "container.threaded_lid",
    ],
)
def test_vase_lamp_and_pot_generators_export_real_stl(model_id):
    _, _, workplane = generate_model(model_id, {})

    stl = export_stl_bytes(workplane)
    assert len(stl) > 84


def test_threaded_pot_has_helical_thread_geometry():
    _, _, workplane = generate_model("container.threaded_lid", {})

    assert len(workplane.val().Solids()) == 2
    assert len(mesh_payload(workplane)["triangles"]) > 5000


def test_catalog_parameter_validation_rejects_unknown_and_nonfinite_values():
    spec = get_model_spec("vase.cylindrical")

    with pytest.raises(CatalogValidationError, match="desconhecidos"):
        validate_parameters(spec, {"diameter": 80})
    with pytest.raises(CatalogValidationError, match="inválidos"):
        validate_parameters(spec, {"height": float("inf")})


def test_estimate_supports_only_pla_and_petg():
    from app.services.calculations.estimates import (
        CalculationValidationError,
        calculate_estimate,
    )

    pla = calculate_estimate(10000, "PLA", 20)
    petg = calculate_estimate(10000, "PETG", 20)

    assert pla["weight_g"] == pytest.approx(2.48)
    assert petg["weight_g"] == pytest.approx(2.54)
    assert pla["filament_length_m"] > 0
    assert pla["estimate_method"] == "geometric-hypothesis"

    with pytest.raises(CalculationValidationError, match="PLA ou PETG"):
        calculate_estimate(10000, "ABS", 20)


def test_lamp_preview_rejects_excessive_opening_count():
    with pytest.raises(CatalogValidationError, match="320"):
        generate_model(
            "lamp.perforated",
            {"columns": 40, "rows": 24},
        )
