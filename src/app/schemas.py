from __future__ import annotations

from pydantic import AnyHttpUrl, BaseModel, Field, TypeAdapter, field_validator

_url_validator = TypeAdapter(AnyHttpUrl)


class BookmarkCreate(BaseModel):
    url: str
    title: str = Field(..., min_length=1)
    tags: list[str] = Field(default_factory=list)

    @field_validator("url")
    @classmethod
    def validate_url(cls, v: str) -> str:
        _url_validator.validate_python(v)
        return v


class BookmarkUpdate(BaseModel):
    url: str
    title: str = Field(..., min_length=1)
    tags: list[str] = Field(default_factory=list)

    @field_validator("url")
    @classmethod
    def validate_url(cls, v: str) -> str:
        _url_validator.validate_python(v)
        return v


class BookmarkResponse(BaseModel):
    id: int
    url: str
    title: str
    tags: list[str]
    created_at: str
