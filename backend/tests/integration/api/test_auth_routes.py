from urllib.parse import parse_qs, urlparse

from app.api.routes import auth


def register(client, email="ada@example.com", password="Password123!"):
    return client.post(
        "/api/auth/register",
        json={"name": "Ada Lovelace", "email": email, "password": password},
    )


def test_register_creates_user_and_issues_httponly_cookie(client):
    response = register(client, email=" ADA@EXAMPLE.COM ")

    assert response.status_code == 201
    assert response.json["user"] == {
        "id": 1,
        "name": "Ada Lovelace",
        "email": "ada@example.com",
    }
    cookie = client.get_cookie("hbdv_access", path="/api")
    assert cookie is not None
    assert cookie.http_only is True
    assert cookie.same_site == "Lax"
    assert cookie.path == "/api"

    current_user = client.get("/api/auth/me")
    assert current_user.status_code == 200
    assert current_user.json["user"]["email"] == "ada@example.com"


def test_registration_rejects_duplicate_email_and_invalid_payload(client):
    assert register(client).status_code == 201
    duplicate = register(client, email="ADA@example.com")
    invalid = client.post(
        "/api/auth/register",
        json={"name": "Ada", "email": "invalid", "password": "short"},
    )

    assert duplicate.status_code == 409
    assert duplicate.json["error"]["code"] == "email_already_registered"
    assert invalid.status_code == 400
    assert invalid.json["error"]["code"] == "validation_error"


def test_login_logout_and_revoked_token(client):
    register(client)
    client.post("/api/auth/logout", json={})
    login = client.post(
        "/api/auth/login",
        json={"email": "ADA@EXAMPLE.COM", "password": "Password123!"},
    )
    assert login.status_code == 200
    assert client.get("/api/auth/me").status_code == 200

    logout = client.post("/api/auth/logout", json={})
    assert logout.status_code == 200
    assert client.get("/api/auth/me").status_code == 401
    assert client.get_cookie("hbdv_access", path="/api") is None


def test_login_uses_generic_error_for_unknown_email_and_bad_password(client):
    unknown = client.post(
        "/api/auth/login",
        json={"email": "missing@example.com", "password": "Password123!"},
    )
    register(client)
    wrong_password = client.post(
        "/api/auth/login",
        json={"email": "ada@example.com", "password": "Incorrect123!"},
    )

    assert unknown.status_code == wrong_password.status_code == 401
    assert unknown.json["error"]["message"] == wrong_password.json["error"]["message"]


def test_forgot_password_is_generic_for_existing_and_unknown_users(client, monkeypatch):
    sent = []

    def capture_email(_config, recipient, reset_url):
        sent.append((recipient, reset_url))

    monkeypatch.setattr(auth.routes, "send_password_reset_email", capture_email)
    register(client)

    known = client.post(
        "/api/auth/forgot-password", json={"email": "ada@example.com"}
    )
    unknown = client.post(
        "/api/auth/forgot-password", json={"email": "nobody@example.com"}
    )

    assert known.status_code == unknown.status_code == 202
    assert known.json == unknown.json
    assert len(sent) == 1
    assert sent[0][0] == "ada@example.com"
    token = parse_qs(urlparse(sent[0][1]).query)["token"][0]
    assert token


def test_password_reset_is_single_use_and_revokes_existing_sessions(client, monkeypatch):
    sent = []
    monkeypatch.setattr(
        auth.routes,
        "send_password_reset_email",
        lambda _config, _recipient, url: sent.append(url),
    )
    register(client)
    assert client.post(
        "/api/auth/forgot-password", json={"email": "ada@example.com"}
    ).status_code == 202
    token = parse_qs(urlparse(sent[0]).query)["token"][0]

    reset = client.post(
        "/api/auth/reset-password",
        json={"token": token, "password": "NewPassword456!"},
    )
    assert reset.status_code == 200
    assert client.get("/api/auth/me").status_code == 401
    replay = client.post(
        "/api/auth/reset-password",
        json={"token": token, "password": "AnotherPassword789!"},
    )
    assert replay.status_code == 400

    old_password = client.post(
        "/api/auth/login",
        json={"email": "ada@example.com", "password": "Password123!"},
    )
    new_password = client.post(
        "/api/auth/login",
        json={"email": "ada@example.com", "password": "NewPassword456!"},
    )
    assert old_password.status_code == 401
    assert new_password.status_code == 200


def test_forgot_password_requires_smtp_configuration_for_all_accounts(app, client):
    app.config["SMTP_HOST"] = ""

    response = client.post(
        "/api/auth/forgot-password", json={"email": "ada@example.com"}
    )

    assert response.status_code == 503
    assert response.json["error"]["code"] == "recovery_unavailable"


def test_auth_mutations_reject_untrusted_origins_and_non_json(client):
    untrusted = client.post(
        "/api/auth/register",
        json={"name": "Ada", "email": "ada@example.com", "password": "Password123!"},
        headers={"Origin": "https://attacker.example"},
    )
    form_encoded = client.post(
        "/api/auth/register",
        data="email=ada%40example.com",
        content_type="application/x-www-form-urlencoded",
    )

    assert untrusted.status_code == 403
    assert form_encoded.status_code == 415
