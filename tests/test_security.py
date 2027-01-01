import pytest
from pydantic import ValidationError

from app.core.config import Settings
from app.core.rate_limit import login_rate_limiter


def test_secret_key_requires_at_least_32_characters():
    values = {
        "DATABASE_URL": "postgresql+psycopg2://postgres:postgres@localhost/test_db",
        "ALGORITHM": "HS256",
        "ACCESS_TOKEN_EXPIRE_MINUTES": 30,
    }
    with pytest.raises(ValidationError, match="at least 32 characters"):
        Settings(**values, SECRET_KEY="too-short")
    settings = Settings(**values, SECRET_KEY="a-secret-key-with-more-than-32-characters")
    assert len(settings.SECRET_KEY) >= 32


def test_login_rate_limiter_blocks_after_five_failed_attempts(client):
    login_rate_limiter.reset()
    try:
        for _ in range(5):
            response = client.post(
                "/api/auth/login",
                data={"username": "missing@example.com", "password": "invalid-password"},
            )
            assert response.status_code == 400
        limited = client.post(
            "/api/auth/login",
            data={"username": "missing@example.com", "password": "invalid-password"},
        )
        assert limited.status_code == 429
        assert limited.headers["retry-after"]
    finally:
        login_rate_limiter.reset()
