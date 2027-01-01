from pydantic import BaseModel, ConfigDict, field_validator


class AuthorCreate(BaseModel):
    display_name: str
    bio: str | None = None

    @field_validator("display_name", mode="before")
    @classmethod
    def require_non_empty_display_name(cls, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Display name must not be empty")
        return value.strip()


class AuthorUpdate(BaseModel):
    display_name: str | None = None
    bio: str | None = None

    @field_validator("display_name", mode="before")
    @classmethod
    def require_non_empty_display_name_when_provided(cls, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Display name must not be empty")
        return value.strip()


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
