from pydantic_settings import BaseSettings
from pydantic import ConfigDict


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


settings = Settings()
