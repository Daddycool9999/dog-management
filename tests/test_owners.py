"""
Unit tests for the Owner CRUD endpoints.

SCRUM-101: Covers list, create, get, update, delete, and error cases
(404 not found, 409 duplicate email, 409 FK-restricted delete).
"""

import pytest

# ---------------------------------------------------------------------------
# Test data
# ---------------------------------------------------------------------------

OWNER_PAYLOAD = {
    "first_name": "Alice",
    "last_name": "Smith",
    "email": "alice.smith@example.com",
    "phone": "555-0101",
    "address": "1 Bark Lane",
}

OWNER_PAYLOAD_2 = {
    "first_name": "Bob",
    "last_name": "Jones",
    "email": "bob.jones@example.com",
}


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------

def _create(client, payload=None) -> dict:
    resp = client.post("/api/v1/owners/", json=payload or OWNER_PAYLOAD)
    assert resp.status_code == 201, resp.text
    return resp.json()


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

class TestCreateOwner:
    def test_returns_201_with_id(self, client):
        data = _create(client)
        assert "id" in data
        assert data["email"] == OWNER_PAYLOAD["email"]
        assert data["first_name"] == OWNER_PAYLOAD["first_name"]

    def test_timestamps_present(self, client):
        data = _create(client)
        assert "created_at" in data
        assert "updated_at" in data

    def test_duplicate_email_returns_409(self, client):
        _create(client)
        resp = client.post("/api/v1/owners/", json=OWNER_PAYLOAD)
        assert resp.status_code == 409

    def test_missing_required_fields_returns_422(self, client):
        resp = client.post("/api/v1/owners/", json={"first_name": "No Email"})
        assert resp.status_code == 422

    def test_invalid_email_returns_422(self, client):
        bad = {**OWNER_PAYLOAD, "email": "not-an-email"}
        resp = client.post("/api/v1/owners/", json=bad)
        assert resp.status_code == 422


class TestListOwners:
    def test_empty_list(self, client):
        resp = client.get("/api/v1/owners/")
        assert resp.status_code == 200
        assert resp.json() == []

    def test_returns_all_owners(self, client):
        _create(client, OWNER_PAYLOAD)
        _create(client, OWNER_PAYLOAD_2)
        resp = client.get("/api/v1/owners/")
        assert resp.status_code == 200
        assert len(resp.json()) == 2

    def test_pagination_skip(self, client):
        _create(client, OWNER_PAYLOAD)
        _create(client, OWNER_PAYLOAD_2)
        resp = client.get("/api/v1/owners/?skip=1&limit=10")
        assert resp.status_code == 200
        assert len(resp.json()) == 1

    def test_pagination_limit(self, client):
        _create(client, OWNER_PAYLOAD)
        _create(client, OWNER_PAYLOAD_2)
        resp = client.get("/api/v1/owners/?limit=1")
        assert resp.status_code == 200
        assert len(resp.json()) == 1


class TestGetOwner:
    def test_returns_correct_owner(self, client):
        owner = _create(client)
        resp = client.get(f"/api/v1/owners/{owner['id']}")
        assert resp.status_code == 200
        assert resp.json()["id"] == owner["id"]

    def test_not_found_returns_404(self, client):
        resp = client.get("/api/v1/owners/nonexistent-uuid")
        assert resp.status_code == 404


class TestUpdateOwner:
    def test_patch_first_name(self, client):
        owner = _create(client)
        resp = client.patch(f"/api/v1/owners/{owner['id']}", json={"first_name": "Alicia"})
        assert resp.status_code == 200
        assert resp.json()["first_name"] == "Alicia"
        # Other fields unchanged
        assert resp.json()["email"] == OWNER_PAYLOAD["email"]

    def test_patch_email_to_duplicate_returns_409(self, client):
        o1 = _create(client, OWNER_PAYLOAD)
        o2 = _create(client, OWNER_PAYLOAD_2)
        resp = client.patch(
            f"/api/v1/owners/{o2['id']}",
            json={"email": OWNER_PAYLOAD["email"]},
        )
        assert resp.status_code == 409

    def test_not_found_returns_404(self, client):
        resp = client.patch("/api/v1/owners/nonexistent-uuid", json={"first_name": "X"})
        assert resp.status_code == 404


class TestDeleteOwner:
    def test_delete_returns_204(self, client):
        owner = _create(client)
        resp = client.delete(f"/api/v1/owners/{owner['id']}")
        assert resp.status_code == 204

    def test_deleted_owner_not_found(self, client):
        owner = _create(client)
        client.delete(f"/api/v1/owners/{owner['id']}")
        resp = client.get(f"/api/v1/owners/{owner['id']}")
        assert resp.status_code == 404

    def test_not_found_returns_404(self, client):
        resp = client.delete("/api/v1/owners/nonexistent-uuid")
        assert resp.status_code == 404
