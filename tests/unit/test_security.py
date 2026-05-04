"""Pure unit tests for security utilities (no database required)."""
import pytest
from datetime import timedelta
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_token,
)


class TestPasswordHashing:
    """Unit tests for password hashing functions."""

    def test_hash_password_returns_hash(self):
        hashed = hash_password("mypassword")
        assert hashed != "mypassword"
        assert len(hashed) > 0

    def test_hash_produces_unique_hashes(self):
        hash1 = hash_password("samepassword")
        hash2 = hash_password("samepassword")
        assert hash1 != hash2

    def test_verify_correct_password(self):
        hashed = hash_password("correctpassword")
        assert verify_password("correctpassword", hashed) is True

    def test_verify_wrong_password(self):
        hashed = hash_password("correctpassword")
        assert verify_password("wrongpassword", hashed) is False

    def test_verify_empty_password_fails(self):
        hashed = hash_password("realpassword")
        assert verify_password("", hashed) is False


class TestJWT:
    """Unit tests for JWT token functions."""

    def test_create_and_decode_token(self):
        token = create_access_token(data={"sub": "user-123"})
        user_id = decode_token(token)
        assert user_id == "user-123"

    def test_decode_token_returns_sub(self):
        from uuid import uuid4
        uid = str(uuid4())
        token = create_access_token(data={"sub": uid})
        assert decode_token(token) == uid

    def test_decode_invalid_token_returns_none(self):
        assert decode_token("not.a.valid.token") is None

    def test_decode_empty_token_returns_none(self):
        assert decode_token("") is None

    def test_token_with_custom_expiry(self):
        token = create_access_token(
            data={"sub": "user-456"},
            expires_delta=timedelta(minutes=5),
        )
        assert decode_token(token) == "user-456"

    def test_expired_token_returns_none(self):
        token = create_access_token(
            data={"sub": "user-789"},
            expires_delta=timedelta(seconds=-1),
        )
        assert decode_token(token) is None

    def test_token_without_sub_returns_none(self):
        token = create_access_token(data={"role": "admin"})
        assert decode_token(token) is None
