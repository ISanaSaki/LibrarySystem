from pydantic_settings import BaseSettings
from pydantic import ConfigDict, field_validator


class Settings(BaseSettings):
    DATABASE_URL: str
    SECRET_KEY: str
    ALGORITHM: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int
    DEFAULT_LOAN_DAYS: int = 14
    MAX_ACTIVE_LOANS_PER_USER: int = 3

    model_config = ConfigDict(
        env_file=".env",
        extra="allow", 
    )

    @field_validator("SECRET_KEY")
    @classmethod
    def require_strong_secret_key(cls, value: str) -> str:
        if len(value.strip()) < 32:
            raise ValueError("SECRET_KEY must contain at least 32 characters")
        return value.strip()


settings = Settings()
