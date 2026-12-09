import pytest

from app.design.resolution import (
    ResolutionError,
    performance_warning,
    resolve_profile,
    resolve_segments,
)


def test_named_resolution_profiles():
    assert resolve_segments("very_low") == 16
    assert resolve_segments("low") == 32
    assert resolve_segments("medium") == 64
    assert resolve_segments("high") == 128
    assert resolve_segments("very_high") == 256


def test_numeric_resolution_values():
    for value in (16, 32, 64, 128, 256, 512):
        assert resolve_segments(value) == value


def test_invalid_resolution_is_rejected():
    with pytest.raises(ResolutionError):
        resolve_segments(48)


def test_high_resolution_performance_warning():
    assert performance_warning(resolve_profile("very_high")) is not None
    assert performance_warning(resolve_profile("medium")) is None


def test_preview_and_export_profiles_use_separate_defaults():
    preview = resolve_profile("medium", "medium")
    export = resolve_profile("high", "high")

    assert preview.segments == 64
    assert export.segments == 128
