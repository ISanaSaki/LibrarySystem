from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional


class BookCreate(BaseModel):
    title: str
    description: Optional[str] = None
    author_id: Optional[int] = None


class BookAuthorOut(BaseModel):
    id: int
    display_name: str | None

    model_config = ConfigDict(from_attributes=True)


class BookUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    is_available: Optional[bool] = None


class BookOut(BaseModel):
    id: int
    title: str
    description: Optional[str]
    is_available: bool
    author_id: int
    created_at: datetime
    author: BookAuthorOut

    model_config = ConfigDict(from_attributes=True)
