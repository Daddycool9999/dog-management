"""
Unit tests for the Vaccination (catalogue) CRUD endpoints.

SCRUM-101: Covers list, create, get, update, delete and error cases
(404 not found, 409 duplicate name, 422 validation errors).
"""

# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------

VACC_PAYLOAD = {
    "name": "Rabies",
    "description": "Annual rabies vaccination",
    "manufacturer": "VacciCorp",
    "typical_validity_months": 12,
}

VACC_PAYLOAD_2 = {
    "name": "Parvovirus",
    "typical_validity_months": 36,
}


def _create(client, payload=None) -> dict:
    resp = client.post("/api/v1/vaccinations/", json=payload or VACC_PAYLOAD)
    assert resp.status_code == 201, resp.text
    return resp.json()


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

class TestCreateVaccination:
    def test_returns_201_with_id(self, client):
        data = _create(client)
        assert "id" in data
        assert data["name"] == VACC_PAYLOAD["name"]

    def test_timestamps_present(self, client):
        data = _create(client)
        assert "created_at" in data
        assert "updated_at" in data

    def test_duplicate_name_returns_409(self, client):
        _create(client)
        resp = client.post("/api/v1/vaccinations/", json=VACC_PAYLOAD)
        assert resp.status_code == 409

    def test_missing_name_returns_422(self, client):
        resp = client.post("/api/v1/vaccinations/", json={"manufacturer": "X"})
        assert resp.status_code == 422

    def test_zero_validity_months_returns_422(self, client):
        resp = client.post(
            "/api/v1/vaccinations/",
            json={"name": "TestVacc", "typical_validity_months": 0},
        )
        assert resp.status_code == 422

    def test_negative_validity_months_returns_422(self, client):
        resp = client.post(
            "/api/v1/vaccinations/",
            json={"name": "TestVacc", "typical_validity_months": -6},
        )
        assert resp.status_code == 422


class TestListVaccinations:
    def test_empty_list(self, client):
        resp = client.get("/api/v1/vaccinations/")
        assert resp.status_code == 200
        assert resp.json() == []

    def test_returns_all_vaccinations(self, client):
        _create(client, VACC_PAYLOAD)
        _create(client, VACC_PAYLOAD_2)
        resp = client.get("/api/v1/vaccinations/")
        assert resp.status_code == 200
        assert len(resp.json()) == 2

    def test_pagination_limit(self, client):
        _create(client, VACC_PAYLOAD)
        _create(client, VACC_PAYLOAD_2)
        resp = client.get("/api/v1/vaccinations/?limit=1")
        assert len(resp.json()) == 1


class TestGetVaccination:
    def test_returns_correct_vaccination(self, client):
        vacc = _create(client)
        resp = client.get(f"/api/v1/vaccinations/{vacc['id']}")
        assert resp.status_code == 200
        assert resp.json()["id"] == vacc["id"]
        assert resp.json()["name"] == VACC_PAYLOAD["name"]

    def test_not_found_returns_404(self, client):
        resp = client.get("/api/v1/vaccinations/nonexistent-uuid")
        assert resp.status_code == 404


class TestUpdateVaccination:
    def test_patch_manufacturer(self, client):
        vacc = _create(client)
        resp = client.patch(
            f"/api/v1/vaccinations/{vacc['id']}",
            json={"manufacturer": "NewCorp"},
        )
        assert resp.status_code == 200
        assert resp.json()["manufacturer"] == "NewCorp"
        assert resp.json()["name"] == VACC_PAYLOAD["name"]

    def test_patch_validity_months(self, client):
        vacc = _create(client)
        resp = client.patch(
            f"/api/v1/vaccinations/{vacc['id']}",
            json={"typical_validity_months": 24},
        )
        assert resp.status_code == 200
        assert resp.json()["typical_validity_months"] == 24

    def test_patch_name_to_duplicate_returns_409(self, client):
        v1 = _create(client, VACC_PAYLOAD)
        v2 = _create(client, VACC_PAYLOAD_2)
        resp = client.patch(
            f"/api/v1/vaccinations/{v2['id']}",
            json={"name": VACC_PAYLOAD["name"]},
        )
        assert resp.status_code == 409

    def test_not_found_returns_404(self, client):
        resp = client.patch(
            "/api/v1/vaccinations/nonexistent-uuid",
            json={"manufacturer": "X"},
        )
        assert resp.status_code == 404


class TestDeleteVaccination:
    def test_delete_returns_204(self, client):
        vacc = _create(client)
        resp = client.delete(f"/api/v1/vaccinations/{vacc['id']}")
        assert resp.status_code == 204

    def test_deleted_vaccination_not_found(self, client):
        vacc = _create(client)
        client.delete(f"/api/v1/vaccinations/{vacc['id']}")
        resp = client.get(f"/api/v1/vaccinations/{vacc['id']}")
        assert resp.status_code == 404

    def test_not_found_returns_404(self, client):
        resp = client.delete("/api/v1/vaccinations/nonexistent-uuid")
        assert resp.status_code == 404
