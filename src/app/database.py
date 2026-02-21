from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from typing import Optional


_db_path: str = "bookmarks.db"


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(_db_path)
    conn.row_factory = sqlite3.Row
    return conn


def _row_to_dict(row: sqlite3.Row) -> dict:
    """Convert a database row to a bookmark dict, deserialising tags."""
    d = dict(row)
    d["tags"] = json.loads(d["tags"])
    return d


def init_db(db_path: str) -> None:
    """Initialise the database, creating the bookmarks table if needed."""
    global _db_path
    _db_path = db_path
    conn = _connect()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS bookmarks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            url TEXT NOT NULL,
            title TEXT NOT NULL,
            tags TEXT NOT NULL DEFAULT '[]',
            created_at TEXT NOT NULL
        )
        """
    )
    conn.commit()
    conn.close()


def create_bookmark(url: str, title: str, tags: list[str]) -> dict:
    """Create a bookmark and return the complete record."""
    created_at = datetime.now(timezone.utc).isoformat()
    tags_json = json.dumps(tags)
    conn = _connect()
    cursor = conn.execute(
        "INSERT INTO bookmarks (url, title, tags, created_at) VALUES (?, ?, ?, ?)",
        (url, title, tags_json, created_at),
    )
    bookmark_id = cursor.lastrowid
    conn.commit()
    row = conn.execute("SELECT * FROM bookmarks WHERE id = ?", (bookmark_id,)).fetchone()
    conn.close()
    return _row_to_dict(row)


def get_all_bookmarks(tag: Optional[str] = None) -> list[dict]:
    """Return all bookmarks, optionally filtered by tag."""
    conn = _connect()
    rows = conn.execute("SELECT * FROM bookmarks").fetchall()
    conn.close()
    bookmarks = [_row_to_dict(r) for r in rows]
    if tag is not None:
        bookmarks = [b for b in bookmarks if tag in b["tags"]]
    return bookmarks


def get_bookmark(bookmark_id: int) -> Optional[dict]:
    """Return a single bookmark by ID, or None if not found."""
    conn = _connect()
    row = conn.execute("SELECT * FROM bookmarks WHERE id = ?", (bookmark_id,)).fetchone()
    conn.close()
    if row is None:
        return None
    return _row_to_dict(row)


def update_bookmark(
    bookmark_id: int, url: str, title: str, tags: list[str]
) -> Optional[dict]:
    """Update a bookmark. Returns the updated record, or None if not found."""
    conn = _connect()
    existing = conn.execute(
        "SELECT * FROM bookmarks WHERE id = ?", (bookmark_id,)
    ).fetchone()
    if existing is None:
        conn.close()
        return None
    tags_json = json.dumps(tags)
    conn.execute(
        "UPDATE bookmarks SET url = ?, title = ?, tags = ? WHERE id = ?",
        (url, title, tags_json, bookmark_id),
    )
    conn.commit()
    row = conn.execute("SELECT * FROM bookmarks WHERE id = ?", (bookmark_id,)).fetchone()
    conn.close()
    return _row_to_dict(row)


def delete_bookmark(bookmark_id: int) -> bool:
    """Delete a bookmark. Returns True if deleted, False if not found."""
    conn = _connect()
    cursor = conn.execute("DELETE FROM bookmarks WHERE id = ?", (bookmark_id,))
    conn.commit()
    conn.close()
    return cursor.rowcount > 0
