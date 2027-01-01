from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.core.security import MIN_PASSWORD_LENGTH


class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=MIN_PASSWORD_LENGTH)
    role: str = "user"


class UserOut(BaseModel):
    id: int
    email: EmailStr
    role: str

    author_id: int | None = None

    model_config = ConfigDict(from_attributes=True)
