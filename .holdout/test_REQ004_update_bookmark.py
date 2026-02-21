"""
REQ-004: Update Bookmark

Tests that PUT on a bookmark resource endpoint updates the bookmark
and returns HTTP 200, or HTTP 404 when the ID does not exist.

Acceptance criteria covered:
  AC1 - PUT with new title returns 200 with updated title
  AC2 - PUT then GET shows the update persists
  AC3 - PUT on non-existent ID 999 returns 404
"""


class TestUpdateBookmark:
    """PUT /bookmarks/{id}"""

    def test_update_title(self, client, create_bookmark):
        """AC1: PUT with a new title returns 200 with the updated title."""
        created = create_bookmark({
            "url": "https://example.com",
            "title": "Old Title",
            "tags": [],
        })
        bookmark_id = created["id"]

        update_payload = {
            "url": "https://example.com",
            "title": "New Title",
            "tags": [],
        }
        resp = client.put(f"/bookmarks/{bookmark_id}", json=update_payload)
        assert resp.status_code == 200
        body = resp.json()
        assert body["title"] == "New Title"
        assert body["id"] == bookmark_id

    def test_update_persists(self, client, create_bookmark):
        """AC2: PUT then GET reflects the updated data."""
        created = create_bookmark({
            "url": "https://persist-update.example.com",
            "title": "Before Update",
            "tags": ["old"],
        })
        bookmark_id = created["id"]

        update_payload = {
            "url": "https://updated.example.com",
            "title": "After Update",
            "tags": ["new", "updated"],
        }
        put_resp = client.put(f"/bookmarks/{bookmark_id}", json=update_payload)
        assert put_resp.status_code == 200

        get_resp = client.get(f"/bookmarks/{bookmark_id}")
        assert get_resp.status_code == 200
        body = get_resp.json()
        assert body["url"] == "https://updated.example.com"
        assert body["title"] == "After Update"
        assert set(body["tags"]) == {"new", "updated"}

    def test_update_nonexistent_returns_404(self, client):
        """AC3: PUT on non-existent ID returns 404."""
        payload = {
            "url": "https://example.com",
            "title": "Ghost",
            "tags": [],
        }
        resp = client.put("/bookmarks/999", json=payload)
        assert resp.status_code == 404

    def test_update_url(self, client, create_bookmark):
        """URL can be updated."""
        created = create_bookmark({
            "url": "https://old-url.example.com",
            "title": "URL Update",
            "tags": [],
        })
        update_payload = {
            "url": "https://new-url.example.com",
            "title": "URL Update",
            "tags": [],
        }
        resp = client.put(f"/bookmarks/{created['id']}", json=update_payload)
        assert resp.status_code == 200
        assert resp.json()["url"] == "https://new-url.example.com"

    def test_update_tags(self, client, create_bookmark):
        """Tags can be replaced entirely."""
        created = create_bookmark({
            "url": "https://tags-update.example.com",
            "title": "Tags Update",
            "tags": ["alpha"],
        })
        update_payload = {
            "url": "https://tags-update.example.com",
            "title": "Tags Update",
            "tags": ["beta", "gamma"],
        }
        resp = client.put(f"/bookmarks/{created['id']}", json=update_payload)
        assert resp.status_code == 200
        assert set(resp.json()["tags"]) == {"beta", "gamma"}

    def test_update_preserves_id_and_created_at(self, client, create_bookmark):
        """ID and created_at are not changed by an update."""
        created = create_bookmark({
            "url": "https://preserve.example.com",
            "title": "Preserve Fields",
            "tags": [],
        })
        original_id = created["id"]
        original_created = created["created_at"]

        update_payload = {
            "url": "https://preserve.example.com",
            "title": "Updated Preserve",
            "tags": ["new"],
        }
        resp = client.put(f"/bookmarks/{original_id}", json=update_payload)
        assert resp.status_code == 200
        body = resp.json()
        assert body["id"] == original_id
        assert body["created_at"] == original_created

    def test_update_does_not_affect_other_bookmarks(self, client, create_bookmark):
        """Updating one bookmark does not change others."""
        bm1 = create_bookmark({
            "url": "https://bm1.example.com",
            "title": "Bookmark 1",
            "tags": ["first"],
        })
        bm2 = create_bookmark({
            "url": "https://bm2.example.com",
            "title": "Bookmark 2",
            "tags": ["second"],
        })

        client.put(
            f"/bookmarks/{bm1['id']}",
            json={"url": "https://changed.example.com", "title": "Changed", "tags": []},
        )

        resp = client.get(f"/bookmarks/{bm2['id']}")
        assert resp.status_code == 200
        body = resp.json()
        assert body["title"] == "Bookmark 2"
        assert body["url"] == "https://bm2.example.com"
