import pytest
from jose import JWTError
from app.auth.security import hash_password, verify_password, create_access_token, decode_access_token

def test_password_hash_and_verify():
    hashed = hash_password("StrongPassword123")
    assert hashed != "StrongPassword123"
    assert verify_password("StrongPassword123", hashed)

def test_wrong_password_is_rejected():
    hashed = hash_password("StrongPassword123")
    assert not verify_password("WrongPassword123", hashed)

def test_invalid_password_hash_is_rejected():
    assert not verify_password("password", "invalid-hash")

def test_jwt_creation_and_decoding():
    token = create_access_token({"sub": "test-user"})
    payload = decode_access_token(token)
    assert payload["sub"] == "test-user"

def test_invalid_jwt_is_rejected():
    with pytest.raises(JWTError):
        decode_access_token("invalid.token.value")
