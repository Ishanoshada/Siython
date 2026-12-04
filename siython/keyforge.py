"""Passphrase-based key derivation and keyed subkeys for the Sinhala layers."""
import hashlib
import hmac
import os

SALT_LEN = 16
KEY_LEN = 32
PBKDF2_ITERATIONS = 600_000


def new_salt() -> bytes:
    return os.urandom(SALT_LEN)


def derive_key(passphrase: str, salt: bytes) -> bytes:
    if not isinstance(passphrase, str) or not passphrase:
        raise ValueError("passphrase must be a non-empty string")
    if not isinstance(salt, bytes) or len(salt) != SALT_LEN:
        raise ValueError(f"salts must be exactly {SALT_LEN} bytes")
    return hashlib.pbkdf2_hmac(
        "sha256", passphrase.encode("utf-8"), salt, PBKDF2_ITERATIONS, dklen=KEY_LEN
    )


def round_key(key: bytes, round_no: int) -> bytes:
    return hmac.new(key, f"round-{round_no}".encode(), hashlib.sha256).digest()


def decoration_index(rkey: bytes, position: int) -> int:
    """Deterministic pseudo-random value in [0, 4) for a token position."""
    digest = hashlib.sha256(rkey + position.to_bytes(4, "big")).digest()
    return digest[0] % 4
