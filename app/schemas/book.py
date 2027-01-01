from pydantic import BaseModel, ConfigDict, field_validator
from datetime import datetime
from typing import Optional


class BookCreate(BaseModel):
    title: str
    description: Optional[str] = None
    author_id: Optional[int] = None

    @field_validator("title", mode="before")
    @classmethod
    def require_non_empty_title(cls, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Title must not be empty")
        return value.strip()


class BookAuthorOut(BaseModel):
    id: int
    display_name: str | None

    model_config = ConfigDict(from_attributes=True)


class BookUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None

    model_config = ConfigDict(extra="forbid")

    @field_validator("title", mode="before")
    @classmethod
    def require_non_empty_title_when_provided(cls, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Title must not be empty")
        return value.strip()


class BookOut(BaseModel):
    id: int
    title: str
    description: Optional[str]
    is_available: bool
    author_id: int
    created_at: datetime
    author: BookAuthorOut

    model_config = ConfigDict(from_attributes=True)


class BookPage(BaseModel):
    items: list[BookOut]
    total: int
    page: int
    page_size: int
    pages: int
