from pydantic import BaseModel, ConfigDict
from datetime import datetime


class BorrowResponse(BaseModel):
    id: int
    user_id: int
    book_id: int
    borrowed_at: datetime
    returned_at: datetime | None

    model_config = ConfigDict(from_attributes=True)


class BorrowHistoryItem(BaseModel):
    id: int
    book_id: int
    title: str
    borrowed_at: datetime
    returned_at: datetime | None
