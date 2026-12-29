from pydantic import BaseModel, ConfigDict, EmailStr


class UserCreate(BaseModel):
    email: EmailStr
    password: str
    role: str = "user"


class UserOut(BaseModel):
    id: int
    email: EmailStr
    role: str

    author_id: int | None = None

    model_config = ConfigDict(from_attributes=True)
