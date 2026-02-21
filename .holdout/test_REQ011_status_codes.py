"""
REQ-011: HTTP Status Codes

Tests that the API returns the correct HTTP status codes:
  201 for create, 200 for read/update/delete, 404 for not found, 422 for validation.

Acceptance criteria covered:
  AC1 - Successful POST returns 201
  AC2 - Successful GET, PUT, DELETE return 200
  AC3 - GET/PUT/DELETE for non-existent ID return 404
  AC4 - POST/PUT with invalid data return 422
"""


class TestStatusCodes:
    """HTTP status code compliance."""

    # AC1 - 201 for creation
    def test_create_returns_201(self, client):
        """AC1: Successful POST returns 201."""
        resp = client.post(
            "/bookmarks",
            json={"url": "https://status.example.com", "title": "Status Test"},
        )
        assert resp.status_code == 201

    # AC2 - 200 for read/update/delete
    def test_get_list_returns_200(self, client):
        """AC2: GET collection returns 200."""
        resp = client.get("/bookmarks")
        assert resp.status_code == 200

    def test_get_single_returns_200(self, client, create_bookmark):
        """AC2: GET single resource returns 200."""
        created = create_bookmark()
        resp = client.get(f"/bookmarks/{created['id']}")
        assert resp.status_code == 200

    def test_put_returns_200(self, client, create_bookmark):
        """AC2: Successful PUT returns 200."""
        created = create_bookmark()
        resp = client.put(
            f"/bookmarks/{created['id']}",
            json={
                "url": "https://updated-status.example.com",
                "title": "Updated",
                "tags": [],
            },
        )
        assert resp.status_code == 200

    def test_delete_returns_200(self, client, create_bookmark):
        """AC2: Successful DELETE returns 200."""
        created = create_bookmark()
        resp = client.delete(f"/bookmarks/{created['id']}")
        assert resp.status_code == 200

    # AC3 - 404 for non-existent
    def test_get_nonexistent_returns_404(self, client):
        """AC3: GET for non-existent ID returns 404."""
        resp = client.get("/bookmarks/999")
        assert resp.status_code == 404

    def test_put_nonexistent_returns_404(self, client):
        """AC3: PUT for non-existent ID returns 404."""
        resp = client.put(
            "/bookmarks/999",
            json={
                "url": "https://ghost.example.com",
                "title": "Ghost",
                "tags": [],
            },
        )
        assert resp.status_code == 404

    def test_delete_nonexistent_returns_404(self, client):
        """AC3: DELETE for non-existent ID returns 404."""
        resp = client.delete("/bookmarks/999")
        assert resp.status_code == 404

    # AC4 - 422 for invalid data
    def test_post_invalid_returns_422(self, client):
        """AC4: POST with invalid data returns 422."""
        resp = client.post("/bookmarks", json={"url": "not-a-url", "title": "Bad"})
        assert resp.status_code == 422

    def test_put_invalid_returns_422(self, client, create_bookmark):
        """AC4: PUT with invalid data returns 422."""
        created = create_bookmark()
        resp = client.put(
            f"/bookmarks/{created['id']}",
            json={"url": "not-a-url", "title": "Bad", "tags": []},
        )
        assert resp.status_code == 422
