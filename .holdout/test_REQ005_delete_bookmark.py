"""
REQ-005: Delete Bookmark

Tests that DELETE on a bookmark resource endpoint removes it and
returns HTTP 200, or HTTP 404 when the ID does not exist.

Acceptance criteria covered:
  AC1 - DELETE existing bookmark returns 200
  AC2 - GET after DELETE returns 404
  AC3 - DELETE non-existent ID returns 404
"""


class TestDeleteBookmark:
    """DELETE /bookmarks/{id}"""

    def test_delete_existing_bookmark(self, client, create_bookmark):
        """AC1: DELETE on existing bookmark returns 200."""
        created = create_bookmark({
            "url": "https://delete-me.example.com",
            "title": "Delete Me",
        })
        resp = client.delete(f"/bookmarks/{created['id']}")
        assert resp.status_code == 200

    def test_get_after_delete_returns_404(self, client, create_bookmark):
        """AC2: GET after deletion returns 404."""
        created = create_bookmark({
            "url": "https://gone.example.com",
            "title": "Gone Soon",
        })
        bookmark_id = created["id"]

        delete_resp = client.delete(f"/bookmarks/{bookmark_id}")
        assert delete_resp.status_code == 200

        get_resp = client.get(f"/bookmarks/{bookmark_id}")
        assert get_resp.status_code == 404

    def test_delete_nonexistent_returns_404(self, client):
        """AC3: DELETE on non-existent ID returns 404."""
        resp = client.delete("/bookmarks/999")
        assert resp.status_code == 404

    def test_delete_removes_from_listing(self, client, create_bookmark):
        """Deleted bookmark no longer appears in GET /bookmarks."""
        bm1 = create_bookmark({
            "url": "https://stay.example.com",
            "title": "Stay",
        })
        bm2 = create_bookmark({
            "url": "https://remove.example.com",
            "title": "Remove",
        })

        client.delete(f"/bookmarks/{bm2['id']}")

        resp = client.get("/bookmarks")
        assert resp.status_code == 200
        ids = [bm["id"] for bm in resp.json()]
        assert bm1["id"] in ids
        assert bm2["id"] not in ids

    def test_double_delete_returns_404(self, client, create_bookmark):
        """Deleting the same bookmark twice: second attempt returns 404."""
        created = create_bookmark({
            "url": "https://double-delete.example.com",
            "title": "Double Delete",
        })
        bookmark_id = created["id"]

        first = client.delete(f"/bookmarks/{bookmark_id}")
        assert first.status_code == 200

        second = client.delete(f"/bookmarks/{bookmark_id}")
        assert second.status_code == 404

    def test_delete_does_not_affect_other_bookmarks(self, client, create_bookmark):
        """Deleting one bookmark leaves others intact."""
        bm1 = create_bookmark({
            "url": "https://keep.example.com",
            "title": "Keep",
            "tags": ["safe"],
        })
        bm2 = create_bookmark({
            "url": "https://discard.example.com",
            "title": "Discard",
        })

        client.delete(f"/bookmarks/{bm2['id']}")

        resp = client.get(f"/bookmarks/{bm1['id']}")
        assert resp.status_code == 200
        assert resp.json()["title"] == "Keep"
