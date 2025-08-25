import base64, os, hmac, hashlib, secrets
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.backends import default_backend

from .config import settings

MASTER = base64.b64decode(settings.MASTER_KEY_BASE64)

def hkdf_derive(salt: bytes, info: bytes, length: int = 32) -> bytes:
    hkdf = HKDF(
        algorithm=hashes.SHA256(),
        length=length,
        salt=salt,
        info=info,
        backend=default_backend(),
    )
    return hkdf.derive(MASTER)

def derive_user_key(user_id: str, created_at_iso: str) -> bytes:
    salt = hashlib.sha256(f"salt:{user_id}:{created_at_iso}".encode()).digest()
    info = b"lockbox-user-file-key"
    return hkdf_derive(salt, info, 32)  # AES-256 key

def encrypt_for_user(key: bytes, plaintext: bytes) -> bytes:
    iv = os.urandom(12)
    aesgcm = AESGCM(key)
    ct = aesgcm.encrypt(iv, plaintext, None)  # returns ciphertext||tag
    # Node format: [version(1)][iv(12)][tag(16)][ciphertext]
    version = b"\x01"
    tag = ct[-16:]
    ciphertext = ct[:-16]
    return version + iv + tag + ciphertext

def decrypt_for_user(key: bytes, payload: bytes) -> bytes:
    if len(payload) < 1 + 12 + 16:
        raise ValueError("invalid payload")
    version = payload[0]
    if version != 1:
        raise ValueError("unsupported version")
    iv = payload[1:13]
    tag = payload[13:29]
    ciphertext = payload[29:]
    aesgcm = AESGCM(key)
    ct = ciphertext + tag
    return aesgcm.decrypt(iv, ct, None)
