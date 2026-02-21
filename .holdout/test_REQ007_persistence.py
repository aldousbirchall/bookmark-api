"""
REQ-007: SQLite Persistence

Tests that bookmark data persists across application restarts by
creating a new TestClient against the same database file.

Acceptance criteria covered:
  AC1 - Created bookmark survives app restart
  AC2 - Creates, updates, and deletes are all durable
"""
import importlib
import os

from fastapi.testclient import TestClient


def _make_client():
    """Create a fresh TestClient by reloading the app module.

    This simulates an application restart: the app re-initialises but
    the DATABASE_URL still points at the same file.
    """
    import app.main as main_module
    importlib.reload(main_module)
    from app.main import app
    return TestClient(app)


class TestPersistence:
    """Data survives application restarts."""

    def test_created_bookmark_survives_restart(self, tmp_path):
        """AC1: A created bookmark is retrievable after a restart."""
        db_path = tmp_path / "persist.db"
        os.environ["DATABASE_URL"] = f"sqlite:///{db_path}"

        client1 = _make_client()
        with client1:
            resp = client1.post(
                "/bookmarks",
                json={
                    "url": "https://durable.example.com",
                    "title": "Durable",
                    "tags": ["persist"],
                },
            )
            assert resp.status_code == 201
            bookmark_id = resp.json()["id"]
            original = resp.json()

        # "Restart" the application
        client2 = _make_client()
        with client2:
            resp = client2.get(f"/bookmarks/{bookmark_id}")
            assert resp.status_code == 200
            body = resp.json()
            assert body["url"] == original["url"]
            assert body["title"] == original["title"]
            assert body["tags"] == original["tags"]
            assert body["created_at"] == original["created_at"]

        os.environ.pop("DATABASE_URL", None)

    def test_all_operations_durable(self, tmp_path):
        """AC2: Creates, updates, and deletes are all durable across restart."""
        db_path = tmp_path / "durable.db"
        os.environ["DATABASE_URL"] = f"sqlite:///{db_path}"

        client1 = _make_client()
        with client1:
            # Create three bookmarks
            ids = []
            for i in range(3):
                resp = client1.post(
                    "/bookmarks",
                    json={
                        "url": f"https://durable-{i}.example.com",
                        "title": f"Durable {i}",
                        "tags": [f"tag{i}"],
                    },
                )
                assert resp.status_code == 201
                ids.append(resp.json()["id"])

            # Update the second
            client1.put(
                f"/bookmarks/{ids[1]}",
                json={
                    "url": "https://updated.example.com",
                    "title": "Updated",
                    "tags": ["changed"],
                },
            )

            # Delete the third
            client1.delete(f"/bookmarks/{ids[2]}")

        # Restart
        client2 = _make_client()
        with client2:
            # First bookmark unchanged
            resp = client2.get(f"/bookmarks/{ids[0]}")
            assert resp.status_code == 200
            assert resp.json()["title"] == "Durable 0"

            # Second bookmark was updated
            resp = client2.get(f"/bookmarks/{ids[1]}")
            assert resp.status_code == 200
            assert resp.json()["title"] == "Updated"
            assert resp.json()["url"] == "https://updated.example.com"

            # Third bookmark was deleted
            resp = client2.get(f"/bookmarks/{ids[2]}")
            assert resp.status_code == 404

        os.environ.pop("DATABASE_URL", None)
