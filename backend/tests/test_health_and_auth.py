"""Tests for health, configuration, password hashing, and JWT authentication."""

from app.api.auth import (
    create_access_token,
    get_or_create_demo_user,
    hash_password,
    verify_password,
)
from app.cache.redis_client import cache_client
from app.config import get_settings
from app.database.session import SessionLocal, init_db
from jose import jwt


def test_settings_and_cache_health():
    settings = get_settings()
    assert settings.APP_NAME == "DocumentPro"
    health = cache_client.health()
    assert health["status"] == "ok"


def test_password_hashing_and_jwt():
    init_db()
    hashed = hash_password("Enterprise2026!")
    assert verify_password("Enterprise2026!", hashed) is True
    assert verify_password("WrongPass", hashed) is False

    token = create_access_token({"sub": "isha.shrivastava@documentpro.ai"})
    settings = get_settings()
    payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    assert payload["sub"] == "isha.shrivastava@documentpro.ai"

    db = SessionLocal()
    try:
        user = get_or_create_demo_user(db)
        assert user.email == "isha.shrivastava@documentpro.ai"
    finally:
        db.close()
