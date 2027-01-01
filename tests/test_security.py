import pytest
from pathlib import Path
from fastapi import HTTPException
from pydantic import ValidationError

from app.core.config import Settings
from app.core.security import get_password_hash
from app.core.rate_limit import LoginRateLimiter, login_rate_limiter
from app.models.user import User
from conftest import login_headers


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


def test_env_example_secret_placeholder_is_rejected_at_startup():
    example_path = Path(__file__).resolve().parents[1] / ".env.example"
    placeholder = next(
        line.partition("=")[2]
        for line in example_path.read_text(encoding="utf-8").splitlines()
        if line.startswith("SECRET_KEY=")
    )
    with pytest.raises(ValidationError, match="placeholder value"):
        Settings(
            DATABASE_URL="postgresql+psycopg2://postgres:postgres@localhost/test_db",
            SECRET_KEY=placeholder,
            ALGORITHM="HS256",
            ACCESS_TOKEN_EXPIRE_MINUTES=30,
        )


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


def test_successful_login_for_another_account_does_not_clear_failures(client):
    login_rate_limiter.reset()
    try:
        for email in ("limited-account@example.com", "valid-account@example.com"):
            assert client.post(
                "/api/auth/register",
                json={"email": email, "password": "valid-password"},
            ).status_code == 200
        for _ in range(5):
            failed = client.post(
                "/api/auth/login",
                data={"username": "limited-account@example.com", "password": "wrong-password"},
            )
            assert failed.status_code == 400

        successful = client.post(
            "/api/auth/login",
            data={"username": "valid-account@example.com", "password": "valid-password"},
        )
        assert successful.status_code == 200
        still_limited = client.post(
            "/api/auth/login",
            data={"username": "limited-account@example.com", "password": "valid-password"},
        )
        assert still_limited.status_code == 429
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


def test_admin_cannot_deactivate_their_own_account(client):
    db = client.app.state.testing_session_local()
    try:
        admin = User(
            email="self-admin@example.com",
            hashed_password=get_password_hash("admin-password"),
            role="admin",
        )
        db.add(admin)
        db.commit()
        admin_id = admin.id
    finally:
        db.close()

    headers = login_headers(client, "self-admin@example.com", "admin-password")
    response = client.patch(
        f"/api/users/{admin_id}/status",
        json={"is_active": False},
        headers=headers,
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "Administrators cannot deactivate their own account"
    assert client.get("/api/users/me", headers=headers).status_code == 200
