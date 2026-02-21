"""
REQ-002: List All Bookmarks

Tests that GET on the bookmarks collection endpoint returns all
bookmarks as a JSON array with HTTP 200.

Acceptance criteria covered:
  AC1 - Empty database returns 200 with []
  AC2 - Three bookmarks exist returns 200 with all three
"""


class TestListBookmarks:
    """GET /bookmarks"""

    def test_list_empty(self, client):
        """AC1: No bookmarks exist, returns 200 with empty list."""
        resp = client.get("/bookmarks")
        assert resp.status_code == 200
        assert resp.json() == []

    def test_list_returns_all_bookmarks(self, client, create_bookmark):
        """AC2: Three bookmarks exist, returns all three."""
        created = []
        for i in range(3):
            bm = create_bookmark({
                "url": f"https://example.com/{i}",
                "title": f"Bookmark {i}",
                "tags": [f"tag{i}"],
            })
            created.append(bm)

        resp = client.get("/bookmarks")
        assert resp.status_code == 200
        body = resp.json()
        assert isinstance(body, list)
        assert len(body) == 3

        returned_ids = {bm["id"] for bm in body}
        expected_ids = {bm["id"] for bm in created}
        assert returned_ids == expected_ids

    def test_list_returns_complete_bookmark_objects(self, client, create_bookmark):
        """Each item in the list has the full bookmark structure."""
        create_bookmark({
            "url": "https://complete.example.com",
            "title": "Complete",
            "tags": ["full"],
        })

        resp = client.get("/bookmarks")
        assert resp.status_code == 200
        body = resp.json()
        assert len(body) == 1
        bm = body[0]
        assert "id" in bm
        assert "url" in bm
        assert "title" in bm
        assert "tags" in bm
        assert "created_at" in bm

    def test_list_after_creating_one(self, client, create_bookmark):
        """Single bookmark returns a list of length 1."""
        create_bookmark()
        resp = client.get("/bookmarks")
        assert resp.status_code == 200
        assert len(resp.json()) == 1

    def test_list_preserves_bookmark_data(self, client, create_bookmark):
        """Listed bookmarks contain the same data as when created."""
        original = create_bookmark({
            "url": "https://data-check.example.com",
            "title": "Data Check",
            "tags": ["alpha", "beta"],
        })

        resp = client.get("/bookmarks")
        assert resp.status_code == 200
        listed = resp.json()[0]
        assert listed["url"] == original["url"]
        assert listed["title"] == original["title"]
        assert listed["tags"] == original["tags"]
        assert listed["id"] == original["id"]
