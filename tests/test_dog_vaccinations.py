"""
Unit tests for the DogVaccination (administration record) CRUD endpoints.

SCRUM-101: Covers list (with dog filter), create, get, update, delete and
error cases (404 for missing FK entities, 422 date ordering violation).
"""

# ---------------------------------------------------------------------------
# Helpers – build the full prerequisite graph: owner → dog, vet, vaccination
# ---------------------------------------------------------------------------

def _create_owner(client) -> dict:
    resp = client.post(
        "/api/v1/owners/",
        json={"first_name": "Dave", "last_name": "Brown", "email": "dave@example.com"},
    )
    assert resp.status_code == 201, resp.text
    return resp.json()


def _create_dog(client, owner_id: str) -> dict:
    resp = client.post(
        "/api/v1/dogs/",
        json={"name": "Fido", "owner_id": owner_id},
    )
    assert resp.status_code == 201, resp.text
    return resp.json()


def _create_vet(client) -> dict:
    resp = client.post(
        "/api/v1/vets/",
        json={
            "first_name": "Dr",
            "last_name": "Paws",
            "license_number": "VET-001",
            "clinic_name": "Paws Clinic",
        },
    )
    assert resp.status_code == 201, resp.text
    return resp.json()


def _create_vaccination(client) -> dict:
    resp = client.post(
        "/api/v1/vaccinations/",
        json={"name": "Rabies", "typical_validity_months": 12},
    )
    assert resp.status_code == 201, resp.text
    return resp.json()


def _make_prereqs(client) -> dict:
    """Create and return all prerequisite entities."""
    owner = _create_owner(client)
    dog = _create_dog(client, owner["id"])
    vet = _create_vet(client)
    vacc = _create_vaccination(client)
    return {"owner": owner, "dog": dog, "vet": vet, "vacc": vacc}


def _create_dv(client, dog_id: str, vaccination_id: str, vet_id: str, overrides: dict = None) -> dict:
    payload = {
        "dog_id": dog_id,
        "vaccination_id": vaccination_id,
        "vet_id": vet_id,
        "administered_at": "2025-01-15",
        "expires_at": "2026-01-15",
        "batch_number": "BATCH-XYZ",
    }
    if overrides:
        payload.update(overrides)
    resp = client.post("/api/v1/dog-vaccinations/", json=payload)
    assert resp.status_code == 201, resp.text
    return resp.json()


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

class TestCreateDogVaccination:
    def test_returns_201_with_id(self, client):
        p = _make_prereqs(client)
        dv = _create_dv(client, p["dog"]["id"], p["vacc"]["id"], p["vet"]["id"])
        assert "id" in dv
        assert dv["dog_id"] == p["dog"]["id"]
        assert dv["vaccination_id"] == p["vacc"]["id"]
        assert dv["vet_id"] == p["vet"]["id"]

    def test_expires_before_administered_returns_422(self, client):
        p = _make_prereqs(client)
        resp = client.post(
            "/api/v1/dog-vaccinations/",
            json={
                "dog_id": p["dog"]["id"],
                "vaccination_id": p["vacc"]["id"],
                "vet_id": p["vet"]["id"],
                "administered_at": "2025-06-01",
                "expires_at": "2025-01-01",  # before administered_at
            },
        )
        assert resp.status_code == 422

    def test_expires_same_as_administered_returns_422(self, client):
        p = _make_prereqs(client)
        resp = client.post(
            "/api/v1/dog-vaccinations/",
            json={
                "dog_id": p["dog"]["id"],
                "vaccination_id": p["vacc"]["id"],
                "vet_id": p["vet"]["id"],
                "administered_at": "2025-06-01",
                "expires_at": "2025-06-01",
            },
        )
        assert resp.status_code == 422

    def test_invalid_dog_returns_404(self, client):
        p = _make_prereqs(client)
        resp = client.post(
            "/api/v1/dog-vaccinations/",
            json={
                "dog_id": "nonexistent-dog",
                "vaccination_id": p["vacc"]["id"],
                "vet_id": p["vet"]["id"],
                "administered_at": "2025-01-15",
            },
        )
        assert resp.status_code == 404

    def test_invalid_vaccination_returns_404(self, client):
        p = _make_prereqs(client)
        resp = client.post(
            "/api/v1/dog-vaccinations/",
            json={
                "dog_id": p["dog"]["id"],
                "vaccination_id": "nonexistent-vacc",
                "vet_id": p["vet"]["id"],
                "administered_at": "2025-01-15",
            },
        )
        assert resp.status_code == 404

    def test_invalid_vet_returns_404(self, client):
        p = _make_prereqs(client)
        resp = client.post(
            "/api/v1/dog-vaccinations/",
            json={
                "dog_id": p["dog"]["id"],
                "vaccination_id": p["vacc"]["id"],
                "vet_id": "nonexistent-vet",
                "administered_at": "2025-01-15",
            },
        )
        assert resp.status_code == 404


class TestListDogVaccinations:
    def test_empty_list(self, client):
        resp = client.get("/api/v1/dog-vaccinations/")
        assert resp.status_code == 200
        assert resp.json() == []

    def test_returns_records(self, client):
        p = _make_prereqs(client)
        _create_dv(client, p["dog"]["id"], p["vacc"]["id"], p["vet"]["id"])
        resp = client.get("/api/v1/dog-vaccinations/")
        assert len(resp.json()) == 1

    def test_filter_by_dog_id(self, client):
        p = _make_prereqs(client)
        _create_dv(client, p["dog"]["id"], p["vacc"]["id"], p["vet"]["id"])
        resp = client.get(f"/api/v1/dog-vaccinations/?dog_id={p['dog']['id']}")
        assert resp.status_code == 200
        assert all(r["dog_id"] == p["dog"]["id"] for r in resp.json())


class TestGetDogVaccination:
    def test_returns_correct_record(self, client):
        p = _make_prereqs(client)
        dv = _create_dv(client, p["dog"]["id"], p["vacc"]["id"], p["vet"]["id"])
        resp = client.get(f"/api/v1/dog-vaccinations/{dv['id']}")
        assert resp.status_code == 200
        assert resp.json()["id"] == dv["id"]

    def test_not_found_returns_404(self, client):
        resp = client.get("/api/v1/dog-vaccinations/nonexistent-uuid")
        assert resp.status_code == 404


class TestUpdateDogVaccination:
    def test_patch_notes(self, client):
        p = _make_prereqs(client)
        dv = _create_dv(client, p["dog"]["id"], p["vacc"]["id"], p["vet"]["id"])
        resp = client.patch(
            f"/api/v1/dog-vaccinations/{dv['id']}",
            json={"notes": "Booster dose administered"},
        )
        assert resp.status_code == 200
        assert resp.json()["notes"] == "Booster dose administered"

    def test_patch_batch_number(self, client):
        p = _make_prereqs(client)
        dv = _create_dv(client, p["dog"]["id"], p["vacc"]["id"], p["vet"]["id"])
        resp = client.patch(
            f"/api/v1/dog-vaccinations/{dv['id']}",
            json={"batch_number": "NEW-BATCH"},
        )
        assert resp.status_code == 200
        assert resp.json()["batch_number"] == "NEW-BATCH"

    def test_not_found_returns_404(self, client):
        resp = client.patch(
            "/api/v1/dog-vaccinations/nonexistent-uuid",
            json={"notes": "Test"},
        )
        assert resp.status_code == 404


class TestDeleteDogVaccination:
    def test_delete_returns_204(self, client):
        p = _make_prereqs(client)
        dv = _create_dv(client, p["dog"]["id"], p["vacc"]["id"], p["vet"]["id"])
        resp = client.delete(f"/api/v1/dog-vaccinations/{dv['id']}")
        assert resp.status_code == 204

    def test_deleted_record_not_found(self, client):
        p = _make_prereqs(client)
        dv = _create_dv(client, p["dog"]["id"], p["vacc"]["id"], p["vet"]["id"])
        client.delete(f"/api/v1/dog-vaccinations/{dv['id']}")
        resp = client.get(f"/api/v1/dog-vaccinations/{dv['id']}")
        assert resp.status_code == 404

    def test_not_found_returns_404(self, client):
        resp = client.delete("/api/v1/dog-vaccinations/nonexistent-uuid")
        assert resp.status_code == 404
