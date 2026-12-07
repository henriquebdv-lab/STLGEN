from app.websocket import socketio


def register(client):
    return client.post(
        "/api/auth/register",
        json={
            "name": "Ada Lovelace",
            "email": "ada@example.com",
            "password": "Password123!",
        },
    )


def preview_payload():
    return {
        "protocol_version": 1,
        "request_id": "c07ce42a-7552-4c33-aa32-4e9652d61966",
        "revision": 4,
        "parameters": {
            "height": 110,
            "diameter": 72,
            "wallThickness": 2,
        },
    }


def socket_headers(client):
    cookie = client.get_cookie("hbdv_access", path="/api")
    assert cookie is not None
    return {"Cookie": f"hbdv_access={cookie.value}"}


def test_preview_socket_requires_authenticated_session(app, client):
    socket_client = socketio.test_client(app, namespace="/preview")
    assert not socket_client.is_connected("/preview")

    assert register(client).status_code == 201
    socket_client = socketio.test_client(
        app,
        namespace="/preview",
        headers=socket_headers(client),
    )
    assert socket_client.is_connected("/preview")

    socket_client.disconnect(namespace="/preview")


def test_preview_socket_acknowledges_valid_revision_and_rejects_invalid_values(
    app, client
):
    assert register(client).status_code == 201
    socket_client = socketio.test_client(
        app,
        namespace="/preview",
        headers=socket_headers(client),
    )
    assert socket_client.is_connected("/preview")

    socket_client.emit(
        "preview:parameters",
        preview_payload(),
        namespace="/preview",
    )
    accepted = socket_client.get_received("/preview")
    assert accepted[-1]["name"] == "preview:ack"
    assert accepted[-1]["args"][0]["status"] == "accepted"
    assert accepted[-1]["args"][0]["revision"] == 4
    assert accepted[-1]["args"][0]["stage"] == "client-preview"

    invalid = preview_payload()
    invalid["parameters"]["diameter"] = 1000
    socket_client.emit(
        "preview:parameters",
        invalid,
        namespace="/preview",
    )
    rejected = socket_client.get_received("/preview")
    assert rejected[-1]["name"] == "preview:ack"
    assert rejected[-1]["args"][0]["status"] == "rejected"

    client.post("/api/auth/logout", json={})
    socket_client.emit(
        "preview:parameters",
        preview_payload(),
        namespace="/preview",
    )
    revoked = socket_client.get_received("/preview")
    assert revoked[-1]["args"][0]["status"] == "rejected"
    socket_client.disconnect(namespace="/preview")
