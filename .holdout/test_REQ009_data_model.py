"""
REQ-009: Bookmark Data Model

Tests that each bookmark contains the five required fields with
correct types.

Acceptance criteria covered:
  AC1 - Response has all five fields with correct types
  AC2 - Two bookmarks have distinct integer IDs
"""
from datetime import datetime


class TestDataModel:
    """Bookmark field types and structure."""

    def test_all_fields_present_with_correct_types(self, client, create_bookmark):
        """AC1: Response contains id (int), url (str), title (str),
        tags (list of str), created_at (ISO 8601 str)."""
        bm = create_bookmark({
            "url": "https://model.example.com",
            "title": "Data Model Test",
            "tags": ["type-check"],
        })

        assert isinstance(bm["id"], int)
        assert isinstance(bm["url"], str)
        assert isinstance(bm["title"], str)
        assert isinstance(bm["tags"], list)
        for tag in bm["tags"]:
            assert isinstance(tag, str)
        assert isinstance(bm["created_at"], str)
        # Must be valid ISO 8601
        datetime.fromisoformat(bm["created_at"].replace("Z", "+00:00"))

    def test_two_bookmarks_have_distinct_ids(self, client, create_bookmark):
        """AC2: Two bookmarks have distinct integer IDs."""
        bm1 = create_bookmark({
            "url": "https://first.example.com",
            "title": "First",
        })
        bm2 = create_bookmark({
            "url": "https://second.example.com",
            "title": "Second",
        })

        assert isinstance(bm1["id"], int)
        assert isinstance(bm2["id"], int)
        assert bm1["id"] != bm2["id"]

    def test_created_at_is_reasonable_timestamp(self, client, create_bookmark):
        """created_at should be a recent timestamp (not epoch, not far future)."""
        bm = create_bookmark({
            "url": "https://time.example.com",
            "title": "Timestamp",
        })
        dt = datetime.fromisoformat(bm["created_at"].replace("Z", "+00:00"))
        assert dt.year >= 2024
        assert dt.year <= 2030

    def test_id_is_positive_integer(self, client, create_bookmark):
        """ID should be a positive integer."""
        bm = create_bookmark({
            "url": "https://positive-id.example.com",
            "title": "Positive ID",
        })
        assert bm["id"] > 0

    def test_default_tags_is_list(self, client):
        """When no tags are supplied, the field is a list (not null or missing)."""
        resp = client.post(
            "/bookmarks",
            json={"url": "https://default-tags.example.com", "title": "Default Tags"},
        )
        assert resp.status_code == 201
        assert isinstance(resp.json()["tags"], list)

    def test_get_response_has_same_model(self, client, create_bookmark):
        """GET response has the same five-field structure as POST response."""
        created = create_bookmark({
            "url": "https://get-model.example.com",
            "title": "GET Model",
            "tags": ["check"],
        })

        resp = client.get(f"/bookmarks/{created['id']}")
        assert resp.status_code == 200
        body = resp.json()
        required_fields = {"id", "url", "title", "tags", "created_at"}
        assert required_fields.issubset(set(body.keys()))
        assert isinstance(body["id"], int)
        assert isinstance(body["url"], str)
        assert isinstance(body["title"], str)
        assert isinstance(body["tags"], list)
        assert isinstance(body["created_at"], str)
