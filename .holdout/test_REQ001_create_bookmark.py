"""
REQ-001: Create Bookmark

Tests that POST to the bookmarks endpoint creates a new bookmark with
a server-assigned integer ID, ISO 8601 created_at, persists it, and
returns HTTP 201 with the complete resource.

Acceptance criteria covered:
  AC1 - POST with url, title, tags returns 201 with id, created_at, submitted fields
  AC2 - POST without tags defaults tags to empty list
  AC3 - Persistence across restart (covered more thoroughly in REQ-007)
"""
from datetime import datetime


class TestCreateBookmark:
    """POST /bookmarks"""

    def test_create_with_all_fields(self, client):
        """AC1: POST with url, title, tags returns 201 with complete resource."""
        payload = {
            "url": "https://example.com",
            "title": "Example",
            "tags": ["test"],
        }
        resp = client.post("/bookmarks", json=payload)

        assert resp.status_code == 201
        body = resp.json()
        assert isinstance(body["id"], int)
        assert body["url"] == "https://example.com"
        assert body["title"] == "Example"
        assert body["tags"] == ["test"]
        assert "created_at" in body
        # Validate ISO 8601 by parsing
        datetime.fromisoformat(body["created_at"].replace("Z", "+00:00"))

    def test_create_without_tags_defaults_to_empty_list(self, client):
        """AC2: POST without tags field defaults tags to []."""
        payload = {"url": "https://example.com", "title": "No Tags"}
        resp = client.post("/bookmarks", json=payload)

        assert resp.status_code == 201
        body = resp.json()
        assert body["tags"] == []

    def test_create_returns_server_assigned_id(self, client):
        """AC1: ID is server-assigned and is an integer."""
        payload = {"url": "https://example.com/1", "title": "First"}
        resp = client.post("/bookmarks", json=payload)
        assert resp.status_code == 201
        first_id = resp.json()["id"]
        assert isinstance(first_id, int)

    def test_create_returns_server_assigned_created_at(self, client):
        """AC1: created_at is server-assigned ISO 8601."""
        payload = {"url": "https://example.com/ts", "title": "Timestamp Test"}
        resp = client.post("/bookmarks", json=payload)
        assert resp.status_code == 201
        created_at = resp.json()["created_at"]
        # Should be parseable as ISO 8601
        dt = datetime.fromisoformat(created_at.replace("Z", "+00:00"))
        assert dt.year >= 2020

    def test_create_persists_bookmark(self, client):
        """AC3: Created bookmark is retrievable via GET."""
        payload = {
            "url": "https://persist.example.com",
            "title": "Persist Test",
            "tags": ["persist"],
        }
        create_resp = client.post("/bookmarks", json=payload)
        assert create_resp.status_code == 201
        bookmark_id = create_resp.json()["id"]

        get_resp = client.get(f"/bookmarks/{bookmark_id}")
        assert get_resp.status_code == 200
        body = get_resp.json()
        assert body["url"] == "https://persist.example.com"
        assert body["title"] == "Persist Test"
        assert body["tags"] == ["persist"]

    def test_create_multiple_bookmarks_distinct_ids(self, client):
        """Each created bookmark gets a distinct ID."""
        ids = set()
        for i in range(5):
            resp = client.post(
                "/bookmarks",
                json={"url": f"https://example.com/{i}", "title": f"Bookmark {i}"},
            )
            assert resp.status_code == 201
            ids.add(resp.json()["id"])
        assert len(ids) == 5

    def test_create_with_multiple_tags(self, client):
        """Bookmarks can have multiple tags."""
        payload = {
            "url": "https://multi-tag.example.com",
            "title": "Multi-tag",
            "tags": ["python", "api", "rest", "web"],
        }
        resp = client.post("/bookmarks", json=payload)
        assert resp.status_code == 201
        assert set(resp.json()["tags"]) == {"python", "api", "rest", "web"}

    def test_create_with_empty_tags_list(self, client):
        """Explicitly passing an empty tags list is valid."""
        payload = {
            "url": "https://empty-tags.example.com",
            "title": "Empty Tags",
            "tags": [],
        }
        resp = client.post("/bookmarks", json=payload)
        assert resp.status_code == 201
        assert resp.json()["tags"] == []
