from __future__ import annotations

from fastapi.testclient import TestClient

from src.app.main import app


class TestCreateBookmark:
    def test_create_returns_201(self, client):
        resp = client.post("/bookmarks", json={
            "url": "https://example.com",
            "title": "Example",
            "tags": ["test"],
        })
        assert resp.status_code == 201

    def test_create_returns_complete_bookmark(self, client):
        resp = client.post("/bookmarks", json={
            "url": "https://example.com",
            "title": "Example",
            "tags": ["test"],
        })
        data = resp.json()
        assert "id" in data
        assert isinstance(data["id"], int)
        assert data["title"] == "Example"
        assert data["tags"] == ["test"]
        assert "created_at" in data
        # URL may have trailing slash from Pydantic normalisation
        assert "example.com" in data["url"]

    def test_create_default_tags(self, client):
        resp = client.post("/bookmarks", json={
            "url": "https://example.com",
            "title": "No Tags",
        })
        assert resp.status_code == 201
        assert resp.json()["tags"] == []

    def test_create_invalid_url_returns_422(self, client):
        resp = client.post("/bookmarks", json={
            "url": "not-a-url",
            "title": "Bad",
        })
        assert resp.status_code == 422

    def test_create_empty_title_returns_422(self, client):
        resp = client.post("/bookmarks", json={
            "url": "https://example.com",
            "title": "",
        })
        assert resp.status_code == 422

    def test_create_missing_title_returns_422(self, client):
        resp = client.post("/bookmarks", json={
            "url": "https://example.com",
        })
        assert resp.status_code == 422


class TestGetBookmark:
    def test_get_existing_bookmark(self, client):
        create_resp = client.post("/bookmarks", json={
            "url": "https://example.com",
            "title": "Example",
        })
        bookmark_id = create_resp.json()["id"]
        resp = client.get(f"/bookmarks/{bookmark_id}")
        assert resp.status_code == 200
        assert resp.json()["id"] == bookmark_id
        assert resp.json()["title"] == "Example"

    def test_get_nonexistent_returns_404(self, client):
        resp = client.get("/bookmarks/9999")
        assert resp.status_code == 404


class TestListBookmarks:
    def test_list_empty(self, client):
        resp = client.get("/bookmarks")
        assert resp.status_code == 200
        assert resp.json() == []

    def test_list_returns_all(self, client):
        client.post("/bookmarks", json={"url": "https://a.com", "title": "A"})
        client.post("/bookmarks", json={"url": "https://b.com", "title": "B"})
        resp = client.get("/bookmarks")
        assert len(resp.json()) == 2

    def test_list_filter_by_tag(self, client):
        client.post("/bookmarks", json={
            "url": "https://a.com", "title": "A", "tags": ["python", "dev"],
        })
        client.post("/bookmarks", json={
            "url": "https://b.com", "title": "B", "tags": ["rust"],
        })
        client.post("/bookmarks", json={
            "url": "https://c.com", "title": "C", "tags": ["python"],
        })
        resp = client.get("/bookmarks", params={"tag": "python"})
        assert resp.status_code == 200
        results = resp.json()
        assert len(results) == 2
        titles = {b["title"] for b in results}
        assert titles == {"A", "C"}

    def test_list_filter_no_match(self, client):
        client.post("/bookmarks", json={
            "url": "https://a.com", "title": "A", "tags": ["python"],
        })
        resp = client.get("/bookmarks", params={"tag": "nonexistent"})
        assert resp.status_code == 200
        assert resp.json() == []


class TestUpdateBookmark:
    def test_update_returns_200(self, client):
        create_resp = client.post("/bookmarks", json={
            "url": "https://old.com", "title": "Old",
        })
        bookmark_id = create_resp.json()["id"]
        resp = client.put(f"/bookmarks/{bookmark_id}", json={
            "url": "https://new.com", "title": "New", "tags": ["updated"],
        })
        assert resp.status_code == 200
        data = resp.json()
        assert "new.com" in data["url"]
        assert data["title"] == "New"
        assert data["tags"] == ["updated"]

    def test_update_preserves_created_at(self, client):
        create_resp = client.post("/bookmarks", json={
            "url": "https://old.com", "title": "Old",
        })
        original = create_resp.json()
        resp = client.put(f"/bookmarks/{original['id']}", json={
            "url": "https://new.com", "title": "New",
        })
        assert resp.json()["created_at"] == original["created_at"]

    def test_update_preserves_id(self, client):
        create_resp = client.post("/bookmarks", json={
            "url": "https://old.com", "title": "Old",
        })
        original = create_resp.json()
        resp = client.put(f"/bookmarks/{original['id']}", json={
            "url": "https://new.com", "title": "New",
        })
        assert resp.json()["id"] == original["id"]

    def test_update_nonexistent_returns_404(self, client):
        resp = client.put("/bookmarks/9999", json={
            "url": "https://new.com", "title": "New",
        })
        assert resp.status_code == 404

    def test_update_invalid_url_returns_422(self, client):
        create_resp = client.post("/bookmarks", json={
            "url": "https://old.com", "title": "Old",
        })
        bookmark_id = create_resp.json()["id"]
        resp = client.put(f"/bookmarks/{bookmark_id}", json={
            "url": "not-a-url", "title": "Bad",
        })
        assert resp.status_code == 422


class TestDeleteBookmark:
    def test_delete_returns_ok(self, client):
        create_resp = client.post("/bookmarks", json={
            "url": "https://example.com", "title": "Example",
        })
        bookmark_id = create_resp.json()["id"]
        resp = client.delete(f"/bookmarks/{bookmark_id}")
        assert resp.status_code == 200
        assert resp.json() == {"ok": True}

    def test_delete_actually_removes(self, client):
        create_resp = client.post("/bookmarks", json={
            "url": "https://example.com", "title": "Example",
        })
        bookmark_id = create_resp.json()["id"]
        client.delete(f"/bookmarks/{bookmark_id}")
        resp = client.get(f"/bookmarks/{bookmark_id}")
        assert resp.status_code == 404

    def test_delete_nonexistent_returns_404(self, client):
        resp = client.delete("/bookmarks/9999")
        assert resp.status_code == 404


class TestResponseStructure:
    def test_bookmark_response_has_all_fields(self, client):
        resp = client.post("/bookmarks", json={
            "url": "https://example.com",
            "title": "Example",
            "tags": ["test"],
        })
        data = resp.json()
        assert set(data.keys()) == {"id", "url", "title", "tags", "created_at"}

    def test_created_at_is_iso_format(self, client):
        resp = client.post("/bookmarks", json={
            "url": "https://example.com",
            "title": "Example",
        })
        from datetime import datetime
        created_at = resp.json()["created_at"]
        # Should parse without error
        datetime.fromisoformat(created_at)


class TestPersistence:
    def test_bookmark_persists_across_clients(self, db_path):
        """A bookmark created with one TestClient is retrievable from a second."""
        # First client: create a bookmark
        with TestClient(app) as client1:
            resp = client1.post("/bookmarks", json={
                "url": "https://persist.com",
                "title": "Persistent",
                "tags": ["durable"],
            })
            assert resp.status_code == 201
            bookmark_id = resp.json()["id"]

        # Second client: retrieve the same bookmark from the same DB
        with TestClient(app) as client2:
            resp = client2.get(f"/bookmarks/{bookmark_id}")
            assert resp.status_code == 200
            data = resp.json()
            assert data["title"] == "Persistent"
            assert data["tags"] == ["durable"]
            assert "persist.com" in data["url"]
