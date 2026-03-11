"""
Unit tests for the Dog CRUD endpoints.

SCRUM-101: Covers list (with owner filter), create, get, update, delete, and error
cases (404, 409 duplicate microchip, 422 validation).
"""

# ---------------------------------------------------------------------------
# Helpers – create prerequisite records
# ---------------------------------------------------------------------------

def _create_owner(client) -> dict:
    resp = client.post(
        "/api/v1/owners/",
        json={
            "first_name": "Carol",
            "last_name": "White",
            "email": "carol.white@example.com",
        },
    )
    assert resp.status_code == 201, resp.text
    return resp.json()


def _create_dog(client, owner_id: str, overrides: dict = None) -> dict:
    payload = {
        "name": "Buddy",
        "breed": "Labrador",
        "owner_id": owner_id,
        "sex": "male",
        "weight_kg": 25.5,
        "microchip_number": "CHIP001",
    }
    if overrides:
        payload.update(overrides)
    resp = client.post("/api/v1/dogs/", json=payload)
    assert resp.status_code == 201, resp.text
    return resp.json()


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

class TestCreateDog:
    def test_returns_201_with_id(self, client):
        owner = _create_owner(client)
        dog = _create_dog(client, owner["id"])
        assert "id" in dog
        assert dog["name"] == "Buddy"
        assert dog["owner_id"] == owner["id"]

    def test_invalid_owner_returns_404(self, client):
        resp = client.post(
            "/api/v1/dogs/",
            json={"name": "Ghost", "owner_id": "nonexistent-owner"},
        )
        assert resp.status_code == 404

    def test_duplicate_microchip_returns_409(self, client):
        owner = _create_owner(client)
        _create_dog(client, owner["id"])
        resp = client.post(
            "/api/v1/dogs/",
            json={"name": "Max", "owner_id": owner["id"], "microchip_number": "CHIP001"},
        )
        assert resp.status_code == 409

    def test_invalid_sex_returns_422(self, client):
        owner = _create_owner(client)
        resp = client.post(
            "/api/v1/dogs/",
            json={"name": "Rex", "owner_id": owner["id"], "sex": "alien"},
        )
        assert resp.status_code == 422

    def test_negative_weight_returns_422(self, client):
        owner = _create_owner(client)
        resp = client.post(
            "/api/v1/dogs/",
            json={"name": "Rex", "owner_id": owner["id"], "weight_kg": -5},
        )
        assert resp.status_code == 422

    def test_missing_name_returns_422(self, client):
        owner = _create_owner(client)
        resp = client.post("/api/v1/dogs/", json={"owner_id": owner["id"]})
        assert resp.status_code == 422


class TestListDogs:
    def test_empty_list(self, client):
        resp = client.get("/api/v1/dogs/")
        assert resp.status_code == 200
        assert resp.json() == []

    def test_returns_all_dogs(self, client):
        owner = _create_owner(client)
        _create_dog(client, owner["id"], {"microchip_number": "C1"})
        _create_dog(client, owner["id"], {"microchip_number": "C2", "name": "Max"})
        resp = client.get("/api/v1/dogs/")
        assert len(resp.json()) == 2

    def test_filter_by_owner_id(self, client):
        owner = _create_owner(client)
        _create_dog(client, owner["id"])
        resp = client.get(f"/api/v1/dogs/?owner_id={owner['id']}")
        assert resp.status_code == 200
        data = resp.json()
        assert all(d["owner_id"] == owner["id"] for d in data)


class TestGetDog:
    def test_returns_correct_dog(self, client):
        owner = _create_owner(client)
        dog = _create_dog(client, owner["id"])
        resp = client.get(f"/api/v1/dogs/{dog['id']}")
        assert resp.status_code == 200
        assert resp.json()["id"] == dog["id"]

    def test_not_found_returns_404(self, client):
        resp = client.get("/api/v1/dogs/nonexistent-uuid")
        assert resp.status_code == 404


class TestUpdateDog:
    def test_patch_name(self, client):
        owner = _create_owner(client)
        dog = _create_dog(client, owner["id"])
        resp = client.patch(f"/api/v1/dogs/{dog['id']}", json={"name": "Rex"})
        assert resp.status_code == 200
        assert resp.json()["name"] == "Rex"

    def test_patch_sex(self, client):
        owner = _create_owner(client)
        dog = _create_dog(client, owner["id"])
        resp = client.patch(f"/api/v1/dogs/{dog['id']}", json={"sex": "female"})
        assert resp.status_code == 200
        assert resp.json()["sex"] == "female"

    def test_patch_invalid_owner_returns_404(self, client):
        owner = _create_owner(client)
        dog = _create_dog(client, owner["id"])
        resp = client.patch(
            f"/api/v1/dogs/{dog['id']}", json={"owner_id": "nonexistent-owner"}
        )
        assert resp.status_code == 404

    def test_not_found_returns_404(self, client):
        resp = client.patch("/api/v1/dogs/nonexistent-uuid", json={"name": "Ghost"})
        assert resp.status_code == 404


class TestDeleteDog:
    def test_delete_returns_204(self, client):
        owner = _create_owner(client)
        dog = _create_dog(client, owner["id"])
        resp = client.delete(f"/api/v1/dogs/{dog['id']}")
        assert resp.status_code == 204

    def test_deleted_dog_not_found(self, client):
        owner = _create_owner(client)
        dog = _create_dog(client, owner["id"])
        client.delete(f"/api/v1/dogs/{dog['id']}")
        resp = client.get(f"/api/v1/dogs/{dog['id']}")
        assert resp.status_code == 404

    def test_not_found_returns_404(self, client):
        resp = client.delete("/api/v1/dogs/nonexistent-uuid")
        assert resp.status_code == 404
