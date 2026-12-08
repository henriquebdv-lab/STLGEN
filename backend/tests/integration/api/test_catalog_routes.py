def register(client):
    return client.post(
        "/api/auth/register",
        json={
            "name": "Ada Lovelace",
            "email": "ada@example.com",
            "password": "Password123!",
        },
    )


def test_catalog_requires_authentication_and_lists_models(client):
    unauthorized = client.get("/api/catalog/models")
    assert unauthorized.status_code == 401

    assert register(client).status_code == 201
    response = client.get("/api/catalog/models")

    assert response.status_code == 200
    assert len(response.json["models"]) == 27
    assert {category["id"] for category in response.json["categories"]} == {
        "containers",
        "custom",
        "desk_accessories",
        "lamps",
        "organizers",
        "supports",
        "trays",
        "vases",
    }


def test_catalog_mesh_endpoint_generates_cad_geometry(client):
    assert register(client).status_code == 201

    response = client.post(
        "/api/catalog/models/vase.cylindrical/mesh",
        json={"parameters": {"height": 125, "topDiameter": 90, "bottomDiameter": 70}},
    )

    assert response.status_code == 200
    assert response.json["model_id"] == "vase.cylindrical"
    assert response.json["mesh"]["volume_mm3"] > 0
    assert len(response.json["mesh"]["triangles"]) > 100


def test_catalog_mesh_endpoint_reports_invalid_model_and_parameters(client):
    assert register(client).status_code == 201

    missing_model = client.post(
        "/api/catalog/models/unknown.mesh/mesh", json={"parameters": {}}
    )
    invalid_parameters = client.post(
        "/api/catalog/models/vase.cylindrical/mesh",
        json={"parameters": {"unknown": 10}},
    )

    assert missing_model.status_code == 404
    assert missing_model.json["error"]["code"] == "model_not_found"
    assert invalid_parameters.status_code == 400
    assert invalid_parameters.json["error"]["code"] == "validation_error"


def test_catalog_estimate_endpoint_supports_pla_and_petg(client):
    assert register(client).status_code == 201

    for material in ("PLA", "PETG"):
        response = client.post(
            "/api/catalog/models/vase.cylindrical/estimate",
            json={"parameters": {}, "material": material, "infill_percent": 20},
        )
        assert response.status_code == 200
        assert response.json["estimate"]["material"] == material
        assert response.json["estimate"]["weight_g"] > 0
        assert response.json["estimate"]["filament_length_m"] > 0

    rejected = client.post(
        "/api/catalog/models/vase.cylindrical/estimate",
        json={"parameters": {}, "material": "ABS", "infill_percent": 20},
    )
    assert rejected.status_code == 400


def test_catalog_stl_endpoint_returns_a_real_stl_attachment(client):
    assert register(client).status_code == 201

    response = client.post(
        "/api/catalog/models/vase.cylindrical/stl",
        json={"parameters": {}},
    )

    assert response.status_code == 200
    assert response.mimetype == "model/stl"
    assert response.headers["Content-Disposition"].endswith(
        'filename=vase-cylindrical.stl'
    )
    assert len(response.data) > 84


def test_catalog_generation_rejects_untrusted_origins(client):
    assert register(client).status_code == 201

    response = client.post(
        "/api/catalog/models/vase.cylindrical/mesh",
        json={"parameters": {}},
        headers={"Origin": "https://untrusted.example"},
    )

    assert response.status_code == 403
    assert response.json["error"]["code"] == "origin_not_allowed"


def test_printer_crud_and_sparkx_default(client):
    assert register(client).status_code == 201

    response = client.get("/api/printers")
    assert response.status_code == 200
    assert response.json["printers"][0]["name"] == "SparkX i7"

    created = client.post(
        "/api/printers",
        json={
            "name": "Workbench",
            "width_mm": 300,
            "depth_mm": 300,
            "height_mm": 400,
        },
    )
    assert created.status_code == 201
    printer_id = created.json["printer"]["id"]

    updated = client.put(
        f"/api/printers/{printer_id}",
        json={
            "name": "Workbench Pro",
            "width_mm": 320,
            "depth_mm": 320,
            "height_mm": 420,
        },
    )
    assert updated.status_code == 200

    default = client.post(f"/api/printers/{printer_id}/default", json={})
    assert default.status_code == 200

    removed = client.delete(f"/api/printers/{printer_id}", json={})
    assert removed.status_code == 200


def test_phase6_exports_all_formats_and_includes_printer_warning(client):
    assert register(client).status_code == 201

    for format_name in ("stl", "obj", "3mf"):
        response = client.post(
            f"/api/exports/models/vase.cylindrical/{format_name}",
            json={
                "parameters": {},
                "printer": {"width_mm": 10, "depth_mm": 10, "height_mm": 10},
            },
        )
        assert response.status_code == 200
        assert response.headers["X-HBDV-Format"] == format_name.upper()
        assert response.headers["X-HBDV-Printer-Exceeded"] == "true"
        assert len(response.data) > 84


def test_phase65_design_catalog_is_available_to_authenticated_user(client):
    assert register(client).status_code == 201

    response = client.get("/api/catalog/design")
    assert response.status_code == 200
    assert "gota" in {item["id"] for item in response.json["shapes"]}
    assert "rattan" in {item["id"] for item in response.json["textures"]}
    assert "hexagonal" in {item["id"] for item in response.json["patterns"]}
    assert "escandinavo" in {item["id"] for item in response.json["styles"]}
