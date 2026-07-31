import base64
import hashlib

from cryptography.fernet import Fernet

from app.core.config import settings


def _fernet_key(raw: str) -> bytes:
    try:
        decoded = raw.encode("utf-8")
        Fernet(decoded)
        return decoded
    except Exception:
        digest = hashlib.sha256(raw.encode("utf-8")).digest()
        return base64.urlsafe_b64encode(digest)


_fernet = Fernet(_fernet_key(settings.stream_encryption_key))


def encrypt_secret(value: str | None) -> str | None:
    if value in (None, ""):
        return None
    return _fernet.encrypt(value.encode("utf-8")).decode("utf-8")


def decrypt_secret(value: str | None) -> str | None:
    if not value:
        return None
    return _fernet.decrypt(value.encode("utf-8")).decode("utf-8")

