"""
REQ-010: JSON API Convention

Tests that the API accepts JSON request bodies and returns JSON
responses with Content-Type: application/json.

Acceptance criteria covered:
  AC1 - Successful responses have Content-Type: application/json
  AC2 - Valid JSON bodies are processed correctly
"""


class TestJSONConvention:
    """Content-Type and JSON handling."""

    def test_post_response_content_type(self, client):
        """AC1: POST response has application/json content type."""
        resp = client.post(
            "/bookmarks",
            json={"url": "https://json.example.com", "title": "JSON Test"},
        )
        assert resp.status_code == 201
        assert "application/json" in resp.headers.get("content-type", "")

    def test_get_list_response_content_type(self, client):
        """AC1: GET list response has application/json content type."""
        resp = client.get("/bookmarks")
        assert resp.status_code == 200
        assert "application/json" in resp.headers.get("content-type", "")

    def test_get_single_response_content_type(self, client, create_bookmark):
        """AC1: GET single response has application/json content type."""
        created = create_bookmark()
        resp = client.get(f"/bookmarks/{created['id']}")
        assert resp.status_code == 200
        assert "application/json" in resp.headers.get("content-type", "")

    def test_put_response_content_type(self, client, create_bookmark):
        """AC1: PUT response has application/json content type."""
        created = create_bookmark()
        resp = client.put(
            f"/bookmarks/{created['id']}",
            json={
                "url": "https://updated.example.com",
                "title": "Updated",
                "tags": [],
            },
        )
        assert resp.status_code == 200
        assert "application/json" in resp.headers.get("content-type", "")

    def test_delete_response_content_type(self, client, create_bookmark):
        """AC1: DELETE response has application/json content type."""
        created = create_bookmark()
        resp = client.delete(f"/bookmarks/{created['id']}")
        assert resp.status_code == 200
        assert "application/json" in resp.headers.get("content-type", "")

    def test_valid_json_body_processed(self, client):
        """AC2: A valid JSON body is processed correctly."""
        payload = {
            "url": "https://valid-json.example.com",
            "title": "Valid JSON",
            "tags": ["json"],
        }
        resp = client.post("/bookmarks", json=payload)
        assert resp.status_code == 201
        body = resp.json()
        assert body["url"] == payload["url"]
        assert body["title"] == payload["title"]

    def test_404_response_content_type(self, client):
        """Even error responses should be JSON."""
        resp = client.get("/bookmarks/999")
        assert resp.status_code == 404
        assert "application/json" in resp.headers.get("content-type", "")

    def test_422_response_content_type(self, client):
        """Validation error responses should be JSON."""
        resp = client.post("/bookmarks", json={})
        assert resp.status_code == 422
        assert "application/json" in resp.headers.get("content-type", "")
