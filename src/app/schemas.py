from __future__ import annotations

from pydantic import BaseModel, Field, AnyHttpUrl


class BookmarkCreate(BaseModel):
    url: AnyHttpUrl
    title: str = Field(..., min_length=1)
    tags: list[str] = Field(default_factory=list)


class BookmarkUpdate(BaseModel):
    url: AnyHttpUrl
    title: str = Field(..., min_length=1)
    tags: list[str] = Field(default_factory=list)


class BookmarkResponse(BaseModel):
    id: int
    url: str
    title: str
    tags: list[str]
    created_at: str
