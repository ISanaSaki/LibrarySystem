from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.core.security import MIN_PASSWORD_LENGTH


class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=MIN_PASSWORD_LENGTH)
    role: str = "user"


class UserOut(BaseModel):
    id: int
    email: EmailStr
    role: str
    full_name: str | None
    phone: str | None
    created_at: datetime
    is_active: bool = True
    author_id: int | None = None

    model_config = ConfigDict(from_attributes=True)


class UserUpdate(BaseModel):
    full_name: str | None = None
    phone: str | None = None

    model_config = ConfigDict(extra="forbid")

    @field_validator("full_name", "phone", mode="before")
    @classmethod
    def trim_optional_text(cls, value):
        if value is None:
            return None
        if not isinstance(value, str):
            raise ValueError("Value must be text")
        return value.strip() or None


class PasswordUpdate(BaseModel):
    current_password: str = Field(min_length=1)
    new_password: str = Field(min_length=8)

    model_config = ConfigDict(extra="forbid")


class UserStatusUpdate(BaseModel):
    is_active: bool

    model_config = ConfigDict(extra="forbid")


class AdminUserOut(BaseModel):
    id: int
    email: EmailStr
    full_name: str | None
    role: str
    created_at: datetime
    is_active: bool

    model_config = ConfigDict(from_attributes=True)
