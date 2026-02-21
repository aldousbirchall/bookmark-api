"""
REQ-003: Get Single Bookmark

Tests that GET on a bookmark resource endpoint returns the bookmark
with HTTP 200, or HTTP 404 when the ID does not exist.

Acceptance criteria covered:
  AC1 - GET existing bookmark returns 200 with the bookmark
  AC2 - GET non-existent ID 999 returns 404
"""


class TestGetBookmark:
    """GET /bookmarks/{id}"""

    def test_get_existing_bookmark(self, client, create_bookmark):
        """AC1: GET for an existing ID returns 200 with the bookmark."""
        created = create_bookmark({
            "url": "https://get-test.example.com",
            "title": "Get Test",
            "tags": ["fetch"],
        })
        bookmark_id = created["id"]

        resp = client.get(f"/bookmarks/{bookmark_id}")
        assert resp.status_code == 200
        body = resp.json()
        assert body["id"] == bookmark_id
        assert body["url"] == "https://get-test.example.com"
        assert body["title"] == "Get Test"
        assert body["tags"] == ["fetch"]

    def test_get_nonexistent_bookmark_returns_404(self, client):
        """AC2: GET for non-existent ID 999 returns 404."""
        resp = client.get("/bookmarks/999")
        assert resp.status_code == 404

    def test_get_returns_all_fields(self, client, create_bookmark):
        """Response contains all five bookmark fields."""
        created = create_bookmark()
        resp = client.get(f"/bookmarks/{created['id']}")
        assert resp.status_code == 200
        body = resp.json()
        required_fields = {"id", "url", "title", "tags", "created_at"}
        assert required_fields.issubset(set(body.keys()))

    def test_get_returns_correct_bookmark_among_many(self, client, create_bookmark):
        """When multiple bookmarks exist, GET returns the correct one."""
        bookmarks = []
        for i in range(3):
            bm = create_bookmark({
                "url": f"https://multi-{i}.example.com",
                "title": f"Multi {i}",
            })
            bookmarks.append(bm)

        target = bookmarks[1]
        resp = client.get(f"/bookmarks/{target['id']}")
        assert resp.status_code == 200
        body = resp.json()
        assert body["id"] == target["id"]
        assert body["url"] == target["url"]
        assert body["title"] == target["title"]

    def test_get_nonexistent_high_id(self, client):
        """GET for a very large non-existent ID returns 404."""
        resp = client.get("/bookmarks/999999")
        assert resp.status_code == 404
