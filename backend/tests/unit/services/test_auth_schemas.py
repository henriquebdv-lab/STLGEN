import pytest

from app.schemas.auth import InputError, parse_registration


def test_registration_normalizes_email_and_trims_name():
    name, email, password = parse_registration(
        {"name": "  Ada Lovelace  ", "email": " ADA@EXAMPLE.COM ", "password": "Password123!"}
    )

    assert name == "Ada Lovelace"
    assert email == "ada@example.com"
    assert password == "Password123!"


@pytest.mark.parametrize(
    "password",
    ["short", "x" * 129, None],
)
def test_registration_rejects_password_outside_limits(password):
    with pytest.raises(InputError):
        parse_registration(
            {"name": "Ada", "email": "ada@example.com", "password": password}
        )


def test_registration_rejects_malformed_email():
    with pytest.raises(InputError):
        parse_registration(
            {"name": "Ada", "email": "not-an-email", "password": "Password123!"}
        )
