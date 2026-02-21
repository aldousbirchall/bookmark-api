from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, HTTPException

from src.app import database
from src.app.schemas import BookmarkCreate, BookmarkResponse, BookmarkUpdate

router = APIRouter()


@router.post("/bookmarks", response_model=BookmarkResponse, status_code=201)
def create_bookmark(body: BookmarkCreate):
    result = database.create_bookmark(
        url=str(body.url), title=body.title, tags=body.tags
    )
    return result


@router.get("/bookmarks", response_model=list[BookmarkResponse])
def list_bookmarks(tag: Optional[str] = None):
    return database.get_all_bookmarks(tag=tag)


@router.get("/bookmarks/{bookmark_id}", response_model=BookmarkResponse)
def get_bookmark(bookmark_id: int):
    result = database.get_bookmark(bookmark_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Bookmark not found")
    return result


@router.put("/bookmarks/{bookmark_id}", response_model=BookmarkResponse)
def update_bookmark(bookmark_id: int, body: BookmarkUpdate):
    result = database.update_bookmark(
        bookmark_id=bookmark_id,
        url=str(body.url),
        title=body.title,
        tags=body.tags,
    )
    if result is None:
        raise HTTPException(status_code=404, detail="Bookmark not found")
    return result


@router.delete("/bookmarks/{bookmark_id}")
def delete_bookmark(bookmark_id: int):
    deleted = database.delete_bookmark(bookmark_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Bookmark not found")
    return {"ok": True}
