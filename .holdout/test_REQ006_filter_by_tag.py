"""
REQ-006: Filter Bookmarks by Tag

Tests that GET with a tag query parameter returns only bookmarks
containing that tag, with HTTP 200.

Acceptance criteria covered:
  AC1 - tag=python returns the two bookmarks tagged "python"
  AC2 - tag=nonexistent returns 200 with empty list
"""


class TestFilterByTag:
    """GET /bookmarks?tag=..."""

    def _seed_tagged_bookmarks(self, client):
        """Create three bookmarks with known tag sets."""
        bookmarks = [
            {"url": "https://py-api.example.com", "title": "Python API", "tags": ["python", "api"]},
            {"url": "https://py-web.example.com", "title": "Python Web", "tags": ["python", "web"]},
            {"url": "https://rust.example.com", "title": "Rust Lib", "tags": ["rust"]},
        ]
        created = []
        for bm in bookmarks:
            resp = client.post("/bookmarks", json=bm)
            assert resp.status_code == 201
            created.append(resp.json())
        return created

    def test_filter_by_existing_tag(self, client):
        """AC1: tag=python returns the two bookmarks tagged 'python'."""
        created = self._seed_tagged_bookmarks(client)

        resp = client.get("/bookmarks", params={"tag": "python"})
        assert resp.status_code == 200
        body = resp.json()
        assert len(body) == 2
        returned_titles = {bm["title"] for bm in body}
        assert returned_titles == {"Python API", "Python Web"}

    def test_filter_by_nonexistent_tag(self, client):
        """AC2: tag=nonexistent returns 200 with empty list."""
        self._seed_tagged_bookmarks(client)

        resp = client.get("/bookmarks", params={"tag": "nonexistent"})
        assert resp.status_code == 200
        assert resp.json() == []

    def test_filter_returns_only_matching(self, client):
        """Only bookmarks with the requested tag are returned."""
        self._seed_tagged_bookmarks(client)

        resp = client.get("/bookmarks", params={"tag": "rust"})
        assert resp.status_code == 200
        body = resp.json()
        assert len(body) == 1
        assert body[0]["title"] == "Rust Lib"

    def test_filter_by_tag_shared_across_some(self, client):
        """Tag 'api' only belongs to one of the three seeded bookmarks."""
        self._seed_tagged_bookmarks(client)

        resp = client.get("/bookmarks", params={"tag": "api"})
        assert resp.status_code == 200
        body = resp.json()
        assert len(body) == 1
        assert body[0]["title"] == "Python API"

    def test_filter_on_empty_database(self, client):
        """Filtering with no bookmarks returns empty list."""
        resp = client.get("/bookmarks", params={"tag": "anything"})
        assert resp.status_code == 200
        assert resp.json() == []

    def test_no_filter_returns_all(self, client):
        """GET without tag parameter returns all bookmarks (no filtering)."""
        self._seed_tagged_bookmarks(client)

        resp = client.get("/bookmarks")
        assert resp.status_code == 200
        assert len(resp.json()) == 3
