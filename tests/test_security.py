import pytest
from fastapi import HTTPException
from pydantic import ValidationError

from app.core.config import Settings
from app.core.rate_limit import LoginRateLimiter, login_rate_limiter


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


def test_login_failures_are_isolated_by_ip_and_normalized_email():
    limiter = LoginRateLimiter(account_limit=2, ip_limit=10)
    limiter.record_failure("192.0.2.1", "first@example.com")
    limiter.record_failure("192.0.2.1", "first@example.com")

    limiter.check("192.0.2.1", "second@example.com")
    limiter.record_failure("192.0.2.1", "second@example.com")
    limiter.clear_account("192.0.2.1", "second@example.com")

    with pytest.raises(HTTPException) as blocked:
        limiter.check("192.0.2.1", "FIRST@example.com")
    assert blocked.value.status_code == 429


def test_success_does_not_clear_the_higher_per_ip_login_limit():
    limiter = LoginRateLimiter(account_limit=5, ip_limit=2)
    limiter.record_failure("192.0.2.2", "one@example.com")
    limiter.record_failure("192.0.2.2", "two@example.com")
    limiter.clear_account("192.0.2.2", "one@example.com")
    limiter.clear_account("192.0.2.2", "two@example.com")

    with pytest.raises(HTTPException) as blocked:
        limiter.check("192.0.2.2", "valid-user@example.com")
    assert blocked.value.status_code == 429
