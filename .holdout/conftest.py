"""
Shared fixtures for bookmark-api holdout tests.

Provides database isolation via temporary SQLite files and a fresh
TestClient for each test function.
"""
import os
import tempfile

import pytest
from fastapi.testclient import TestClient


@pytest.fixture(autouse=True)
def _isolated_db(tmp_path):
    """Point the app at a fresh temporary SQLite database for every test.

    Sets the DATABASE_URL environment variable before the app module is
    (re-)imported so that each test gets a completely empty database.
    The environment variable is cleaned up after the test.
    """
    db_path = tmp_path / "test.db"
    os.environ["DATABASE_URL"] = f"sqlite:///{db_path}"
    yield
    os.environ.pop("DATABASE_URL", None)


@pytest.fixture()
def client():
    """Return a fresh TestClient bound to the app.

    Imported inside the fixture so that the app picks up the DATABASE_URL
    set by the _isolated_db fixture.
    """
    # Force re-import so the app sees the new DATABASE_URL
    import importlib
    import app.main as main_module

    importlib.reload(main_module)
    from app.main import app

    with TestClient(app) as c:
        yield c


@pytest.fixture()
def sample_bookmark():
    """Return a valid bookmark payload for convenience."""
    return {
        "url": "https://example.com",
        "title": "Example Bookmark",
        "tags": ["sample", "test"],
    }


@pytest.fixture()
def create_bookmark(client):
    """Factory fixture: call with payload dict, returns the response JSON."""

    def _create(payload=None):
        if payload is None:
            payload = {
                "url": "https://example.com",
                "title": "Example Bookmark",
                "tags": ["sample"],
            }
        resp = client.post("/bookmarks", json=payload)
        assert resp.status_code == 201, f"Unexpected status {resp.status_code}: {resp.text}"
        return resp.json()

    return _create
