from __future__ import annotations

import os

import pytest
from fastapi.testclient import TestClient

from src.app.main import app


@pytest.fixture()
def db_path(tmp_path):
    """Provide a temporary database path for test isolation."""
    path = str(tmp_path / "test.db")
    os.environ["DATABASE_URL"] = path
    yield path
    os.environ.pop("DATABASE_URL", None)


@pytest.fixture()
def client(db_path):
    """Provide a TestClient with a fresh temporary database."""
    with TestClient(app) as c:
        yield c
