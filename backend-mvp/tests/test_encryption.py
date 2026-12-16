
from cryptography.fernet import Fernet
import pytest

from app.config import settings
from app.services.encryption import encrypt_secret, decrypt_secret


@pytest.fixture
def encryption_key(monkeypatch):
    key = Fernet.generate_key().decode()
    monkeypatch.setattr(settings, "encryption_key", key)
    return key


def test_encrypt_and_decrypt_secret(encryption_key):
    original = "my-test-shopify-token"

    encrypted = encrypt_secret(original)
    decrypted = decrypt_secret(encrypted)

    assert encrypted != original
    assert decrypted == original


def test_encryption_produces_different_ciphertexts(encryption_key):
    secret = "same-secret"

    encrypted_one = encrypt_secret(secret)
    encrypted_two = encrypt_secret(secret)

    assert encrypted_one != encrypted_two


def test_encrypt_empty_secret_fails(encryption_key):
    with pytest.raises(ValueError):
        encrypt_secret("")


def test_invalid_encryption_key_fails(monkeypatch):
    monkeypatch.setattr(settings, "encryption_key", "invalid-key")

    with pytest.raises(RuntimeError):
        encrypt_secret("test-secret")


def test_wrong_key_cannot_decrypt_secret(monkeypatch, encryption_key):
    encrypted = encrypt_secret("private-token")

    another_key = Fernet.generate_key().decode()
    monkeypatch.setattr(settings, "encryption_key", another_key)

    with pytest.raises(ValueError):
        decrypt_secret(encrypted)