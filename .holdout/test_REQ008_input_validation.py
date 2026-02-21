"""
REQ-008: Input Validation

Tests that requests with missing or invalid fields return HTTP 422.

Acceptance criteria covered:
  AC1 - Missing url returns 422
  AC2 - Missing title returns 422
  AC3 - url="not-a-url" returns 422
  AC4 - title="" (empty string) returns 422
  AC5 - tags="not-a-list" returns 422
"""


class TestInputValidation:
    """POST /bookmarks with invalid payloads."""

    def test_missing_url(self, client):
        """AC1: POST without url field returns 422."""
        resp = client.post("/bookmarks", json={"title": "No URL"})
        assert resp.status_code == 422

    def test_missing_title(self, client):
        """AC2: POST without title field returns 422."""
        resp = client.post("/bookmarks", json={"url": "https://example.com"})
        assert resp.status_code == 422

    def test_invalid_url(self, client):
        """AC3: POST with url='not-a-url' returns 422."""
        resp = client.post(
            "/bookmarks",
            json={"url": "not-a-url", "title": "Bad URL"},
        )
        assert resp.status_code == 422

    def test_empty_title(self, client):
        """AC4: POST with title='' returns 422."""
        resp = client.post(
            "/bookmarks",
            json={"url": "https://example.com", "title": ""},
        )
        assert resp.status_code == 422

    def test_tags_not_a_list(self, client):
        """AC5: POST with tags='not-a-list' returns 422."""
        resp = client.post(
            "/bookmarks",
            json={
                "url": "https://example.com",
                "title": "Bad Tags",
                "tags": "not-a-list",
            },
        )
        assert resp.status_code == 422

    def test_missing_both_url_and_title(self, client):
        """POST with empty body returns 422."""
        resp = client.post("/bookmarks", json={})
        assert resp.status_code == 422

    def test_url_null(self, client):
        """POST with url=null returns 422."""
        resp = client.post(
            "/bookmarks",
            json={"url": None, "title": "Null URL"},
        )
        assert resp.status_code == 422

    def test_title_null(self, client):
        """POST with title=null returns 422."""
        resp = client.post(
            "/bookmarks",
            json={"url": "https://example.com", "title": None},
        )
        assert resp.status_code == 422

    def test_tags_contains_non_string(self, client):
        """POST with tags containing a non-string element returns 422."""
        resp = client.post(
            "/bookmarks",
            json={
                "url": "https://example.com",
                "title": "Bad Tag Element",
                "tags": [123],
            },
        )
        assert resp.status_code == 422

    def test_update_with_invalid_url(self, client, create_bookmark):
        """PUT with invalid url returns 422."""
        created = create_bookmark()
        resp = client.put(
            f"/bookmarks/{created['id']}",
            json={"url": "not-valid", "title": "OK", "tags": []},
        )
        assert resp.status_code == 422

    def test_update_with_empty_title(self, client, create_bookmark):
        """PUT with empty title returns 422."""
        created = create_bookmark()
        resp = client.put(
            f"/bookmarks/{created['id']}",
            json={"url": "https://example.com", "title": "", "tags": []},
        )
        assert resp.status_code == 422

    def test_validation_returns_descriptive_body(self, client):
        """422 response includes a body (not empty)."""
        resp = client.post("/bookmarks", json={})
        assert resp.status_code == 422
        body = resp.json()
        assert body is not None
        # FastAPI typically returns {"detail": [...]}
        assert "detail" in body or len(body) > 0
