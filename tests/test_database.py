from __future__ import annotations

from src.app.database import (
    create_bookmark,
    delete_bookmark,
    get_all_bookmarks,
    get_bookmark,
    init_db,
    update_bookmark,
)


def test_init_db_creates_table(db_path):
    """init_db should create the bookmarks table without error."""
    # db_path fixture already calls init_db via the app lifespan,
    # but we call it again to verify idempotency.
    init_db(db_path)


def test_create_bookmark(db_path):
    init_db(db_path)
    result = create_bookmark("https://example.com", "Example", ["test"])
    assert result["id"] is not None
    assert result["url"] == "https://example.com"
    assert result["title"] == "Example"
    assert result["tags"] == ["test"]
    assert "created_at" in result


def test_create_bookmark_empty_tags(db_path):
    init_db(db_path)
    result = create_bookmark("https://example.com", "Example", [])
    assert result["tags"] == []


def test_get_bookmark_found(db_path):
    init_db(db_path)
    created = create_bookmark("https://example.com", "Example", [])
    fetched = get_bookmark(created["id"])
    assert fetched is not None
    assert fetched["id"] == created["id"]
    assert fetched["url"] == "https://example.com"


def test_get_bookmark_not_found(db_path):
    init_db(db_path)
    assert get_bookmark(9999) is None


def test_get_all_bookmarks(db_path):
    init_db(db_path)
    create_bookmark("https://a.com", "A", ["x"])
    create_bookmark("https://b.com", "B", ["y"])
    results = get_all_bookmarks()
    assert len(results) == 2


def test_get_all_bookmarks_tag_filter(db_path):
    init_db(db_path)
    create_bookmark("https://a.com", "A", ["python", "dev"])
    create_bookmark("https://b.com", "B", ["rust"])
    create_bookmark("https://c.com", "C", ["python"])
    results = get_all_bookmarks(tag="python")
    assert len(results) == 2
    urls = {b["url"] for b in results}
    assert "https://a.com" in urls
    assert "https://c.com" in urls


def test_get_all_bookmarks_tag_filter_no_match(db_path):
    init_db(db_path)
    create_bookmark("https://a.com", "A", ["python"])
    results = get_all_bookmarks(tag="nonexistent")
    assert len(results) == 0


def test_update_bookmark(db_path):
    init_db(db_path)
    created = create_bookmark("https://example.com", "Old", ["old"])
    updated = update_bookmark(created["id"], "https://new.com", "New", ["new"])
    assert updated is not None
    assert updated["url"] == "https://new.com"
    assert updated["title"] == "New"
    assert updated["tags"] == ["new"]
    assert updated["created_at"] == created["created_at"]
    assert updated["id"] == created["id"]


def test_update_bookmark_not_found(db_path):
    init_db(db_path)
    assert update_bookmark(9999, "https://x.com", "X", []) is None


def test_delete_bookmark(db_path):
    init_db(db_path)
    created = create_bookmark("https://example.com", "Example", [])
    assert delete_bookmark(created["id"]) is True
    assert get_bookmark(created["id"]) is None


def test_delete_bookmark_not_found(db_path):
    init_db(db_path)
    assert delete_bookmark(9999) is False
