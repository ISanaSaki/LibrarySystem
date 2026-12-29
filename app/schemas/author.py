from pydantic import BaseModel, ConfigDict


class AuthorCreate(BaseModel):
    display_name: str
    bio: str | None = None


class AuthorUpdate(BaseModel):
    display_name: str | None = None
    bio: str | None = None


class AuthorResponse(BaseModel):
    id: int
    user_id: int
    display_name: str | None
    bio: str | None

    model_config = ConfigDict(from_attributes=True)


class AuthorSummary(BaseModel):
    id: int
    display_name: str | None
    bio: str | None

    model_config = ConfigDict(from_attributes=True)
