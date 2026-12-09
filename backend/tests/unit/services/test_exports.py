from tempfile import TemporaryDirectory

import pytest

from app.services.exports.exporters import OBJExporter, STLExporter, ThreeMFExporter
from app.services.exports.export_service import ExportService, cache_key
from app.services.catalog.registry import generate_model


def test_exporters_generate_stl_obj_and_3mf():
    _, _, workplane = generate_model("vase.cylindrical", {})

    stl = STLExporter().export(workplane)
    obj = OBJExporter().export(workplane)
    three_mf = ThreeMFExporter().export(workplane)

    assert len(stl) > 84
    assert b"v " in obj
    assert b"f " in obj
    assert len(three_mf) > 100


def test_export_cache_key_includes_required_inputs():
    params_a = {"height": 100}
    params_b = {"height": 110}

    key_a = cache_key("vases", "vase.cylindrical", params_a, "stl")
    key_b = cache_key("vases", "vase.cylindrical", params_b, "stl")

    assert key_a != key_b
    assert len(key_a) == 64


def test_export_service_reuses_cached_file():
    with TemporaryDirectory() as directory:
        service = ExportService(directory)
        first = service.export("vase.cylindrical", {}, "stl")
        second = service.export("vase.cylindrical", {}, "stl")

        assert first.data == second.data
        assert first.filename == second.filename
        assert len(list(__import__("pathlib").Path(directory).glob("*.stl"))) == 1


def test_export_detects_printer_area_exceeded():
    with TemporaryDirectory() as directory:
        service = ExportService(directory)
        result = service.export(
            "vase.cylindrical",
            {},
            "stl",
            {"width_mm": 10, "depth_mm": 10, "height_mm": 10},
        )
        assert result.printer_exceeded is True


def test_export_cache_changes_by_resolution():
    from app.services.exports.export_service import cache_key

    base = {"height": 120}
    low = cache_key("vases", "vase.cylindrical", {**base, "resolution_segments": 32}, "stl")
    high = cache_key("vases", "vase.cylindrical", {**base, "resolution_segments": 128}, "stl")
    assert low != high
