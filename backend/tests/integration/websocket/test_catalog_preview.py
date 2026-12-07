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


def socket_headers(client):
    cookie = client.get_cookie("hbdv_access", path="/api")
    assert cookie is not None
    return {"Cookie": f"hbdv_access={cookie.value}"}


def payload(**updates):
    result = {
        "protocol_version": 1,
        "request_id": "c07ce42a-7552-4c33-aa32-4e9652d61966",
        "revision": 7,
        "model_id": "vase.cylindrical",
        "parameters": {},
    }
    result.update(updates)
    return result


def test_catalog_socket_generates_a_mesh_for_each_revision(app, client):
    assert register(client).status_code == 201
    socket_client = socketio.test_client(
        app,
        namespace="/preview",
        headers=socket_headers(client),
    )
    assert socket_client.is_connected("/preview")

    socket_client.emit("catalog:preview", payload(), namespace="/preview")
    response = socket_client.get_received("/preview")[-1]

    assert response["name"] == "catalog:mesh"
    assert response["args"][0]["status"] == "accepted"
    assert response["args"][0]["revision"] == 7
    assert response["args"][0]["mesh"]["volume_mm3"] > 0
    assert response["args"][0]["mesh"]["triangles"]
    socket_client.disconnect(namespace="/preview")


def test_catalog_socket_rejects_unknown_models(app, client):
    assert register(client).status_code == 201
    socket_client = socketio.test_client(
        app,
        namespace="/preview",
        headers=socket_headers(client),
    )

    socket_client.emit(
        "catalog:preview",
        payload(model_id="vase.missing"),
        namespace="/preview",
    )
    response = socket_client.get_received("/preview")[-1]

    assert response["name"] == "catalog:mesh"
    assert response["args"][0]["status"] == "rejected"
    assert "não encontrado" in response["args"][0]["message"]
    socket_client.disconnect(namespace="/preview")
