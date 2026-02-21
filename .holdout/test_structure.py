"""
Structural Tests: Endpoint Existence and Basic Responsiveness

Verifies that the expected API endpoints exist and respond to HTTP
requests with appropriate status codes (not 405 Method Not Allowed
or 500 Internal Server Error).
"""


class TestEndpointExistence:
    """Verify all documented endpoints exist and respond."""

    def test_post_bookmarks_endpoint_exists(self, client):
        """POST /bookmarks is a valid endpoint."""
        resp = client.post(
            "/bookmarks",
            json={"url": "https://structure.example.com", "title": "Structure"},
        )
        assert resp.status_code != 405, "POST /bookmarks returned 405 Method Not Allowed"
        assert resp.status_code < 500, f"POST /bookmarks returned {resp.status_code}"

    def test_get_bookmarks_endpoint_exists(self, client):
        """GET /bookmarks is a valid endpoint."""
        resp = client.get("/bookmarks")
        assert resp.status_code != 405, "GET /bookmarks returned 405 Method Not Allowed"
        assert resp.status_code < 500, f"GET /bookmarks returned {resp.status_code}"

    def test_get_bookmark_by_id_endpoint_exists(self, client, create_bookmark):
        """GET /bookmarks/{id} is a valid endpoint."""
        created = create_bookmark()
        resp = client.get(f"/bookmarks/{created['id']}")
        assert resp.status_code != 405
        assert resp.status_code < 500

    def test_put_bookmark_endpoint_exists(self, client, create_bookmark):
        """PUT /bookmarks/{id} is a valid endpoint."""
        created = create_bookmark()
        resp = client.put(
            f"/bookmarks/{created['id']}",
            json={
                "url": "https://structure-put.example.com",
                "title": "Updated",
                "tags": [],
            },
        )
        assert resp.status_code != 405
        assert resp.status_code < 500

    def test_delete_bookmark_endpoint_exists(self, client, create_bookmark):
        """DELETE /bookmarks/{id} is a valid endpoint."""
        created = create_bookmark()
        resp = client.delete(f"/bookmarks/{created['id']}")
        assert resp.status_code != 405
        assert resp.status_code < 500

    def test_get_bookmarks_with_tag_param_accepted(self, client):
        """GET /bookmarks?tag=x does not error out."""
        resp = client.get("/bookmarks", params={"tag": "test"})
        assert resp.status_code != 405
        assert resp.status_code < 500

    def test_nonexistent_endpoint_returns_404(self, client):
        """A completely non-existent path returns 404."""
        resp = client.get("/nonexistent")
        assert resp.status_code == 404


class TestAppImport:
    """Verify the app module can be imported."""

    def test_app_is_importable(self):
        """from app.main import app succeeds."""
        from app.main import app
        assert app is not None
