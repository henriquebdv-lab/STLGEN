import pytest

from app.schemas.preview import PreviewPayloadError, parse_preview_update


def valid_payload():
    return {
        "protocol_version": 1,
        "request_id": "c07ce42a-7552-4c33-aa32-4e9652d61966",
        "revision": 3,
        "parameters": {
            "height": 110,
            "diameter": 72,
            "wallThickness": 2,
        },
    }


def test_preview_update_normalizes_values_and_keeps_revision():
    update = parse_preview_update(valid_payload())

    assert update["protocol_version"] == 1
    assert update["revision"] == 3
    assert update["parameters"] == {
        "height": 110.0,
        "diameter": 72.0,
        "wallThickness": 2.0,
    }


@pytest.mark.parametrize(
    "mutate",
    [
        lambda payload: payload.update(protocol_version=2),
        lambda payload: payload.update(request_id="not-a-uuid"),
        lambda payload: payload.update(revision=True),
        lambda payload: payload["parameters"].update(height=float("inf")),
        lambda payload: payload["parameters"].update(wallThickness=36),
        lambda payload: payload["parameters"].update(unexpected=1),
    ],
)
def test_preview_update_rejects_invalid_contract(mutate):
    payload = valid_payload()
    mutate(payload)

    with pytest.raises(PreviewPayloadError):
        parse_preview_update(payload)
