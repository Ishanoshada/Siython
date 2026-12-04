"""AES-GCM encryption with a Sinhala-script envelope representation."""
import base64
import json
import marshal
import os
import types

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from . import hodiya_cipher as hc
from . import keyforge
from . import vyakarana_layer as vl

FORMAT_VERSION = 3
MODE = "aes-256-gcm"
NONCE_LEN = 12
TAG_LEN = 16
# These rounds only format ciphertext; AES-GCM is the security boundary.
PRESENTATION_KEY = b"siython-presentation-v3"


def encoding_status() -> dict:
    return {"mode": "AES-256-GCM authenticated encryption"}


def _validate_depth(depth: int) -> None:
    if not isinstance(depth, int) or isinstance(depth, bool) or depth < 1:
        raise ValueError("depth must be an integer >= 1")


def _associated_data(depth: int, salt: bytes) -> bytes:
    metadata = f"siython:{FORMAT_VERSION}:{MODE}:{depth}".encode("ascii")
    return metadata + b":" + salt


def _encode_ciphertext(ciphertext: bytes, depth: int) -> str:
    tokens = hc.bytes_to_syllables(ciphertext)
    for round_no in range(1, depth + 1):
        tokens = vl.apply_round(tokens, PRESENTATION_KEY, round_no)
    return "".join(tokens)


def _decode_ciphertext(bundle: dict, depth: int) -> bytes:
    ciphertext_length = bundle.get("n")
    if (not isinstance(ciphertext_length, int)
            or isinstance(ciphertext_length, bool)
            or ciphertext_length < TAG_LEN):
        raise ValueError("Invalid encrypted payload length.")

    token_width = hc.SYLLABLE_WIDTH + depth * vl.ORNAMENT_WIDTH
    payload = bundle.get("payload")
    if not isinstance(payload, str) or len(payload) != ciphertext_length * token_width:
        raise ValueError("Malformed envelope payload.")

    tokens = [
        payload[index:index + token_width]
        for index in range(0, len(payload), token_width)
    ]
    for round_no in range(depth, 0, -1):
        tokens = vl.reverse_round(tokens, PRESENTATION_KEY, round_no)

    try:
        return hc.syllables_to_bytes(tokens)
    except KeyError as error:
        raise ValueError("Malformed Sinhala payload.") from error


def encode_bytes(data: bytes, passphrase: str, depth: int = 3) -> dict:
    """Encrypt bytes with AES-256-GCM and encode the ciphertext as Sinhala."""
    _validate_depth(depth)

    salt = keyforge.new_salt()
    key = keyforge.derive_key(passphrase, salt)
    nonce = os.urandom(NONCE_LEN)
    ciphertext = AESGCM(key).encrypt(nonce, data, _associated_data(depth, salt))
    return {
        "v": FORMAT_VERSION,
        "mode": MODE,
        "salt": base64.b64encode(salt).decode("ascii"),
        "nonce": base64.b64encode(nonce).decode("ascii"),
        "depth": depth,
        "n": len(ciphertext),
        "payload": _encode_ciphertext(ciphertext, depth),
    }


def decode_bytes(bundle: dict, passphrase: str) -> bytes:
    """Authenticate and decrypt a version-3 AES-256-GCM envelope."""
    if bundle.get("v") != FORMAT_VERSION:
        raise ValueError(
            f"Unsupported siython envelope version: {bundle.get('v')!r}; "
            f"expected {FORMAT_VERSION}."
        )
    if bundle.get("mode") != MODE:
        raise ValueError(f"Unsupported siython encryption mode: {bundle.get('mode')!r}.")

    depth = bundle.get("depth")
    _validate_depth(depth)

    salt = base64.b64decode(bundle["salt"], validate=True)
    if len(salt) != keyforge.SALT_LEN:
        raise ValueError(f"Salts must be exactly {keyforge.SALT_LEN} bytes.")
    key = keyforge.derive_key(passphrase, salt)
    nonce = base64.b64decode(bundle["nonce"], validate=True)
    if len(nonce) != NONCE_LEN:
        raise ValueError(f"AES-GCM nonces must be exactly {NONCE_LEN} bytes.")

    ciphertext = _decode_ciphertext(bundle, depth)
    return AESGCM(key).decrypt(nonce, ciphertext, _associated_data(depth, salt))


def encode_text(text: str, passphrase: str, depth: int = 3) -> str:
    bundle = encode_bytes(text.encode("utf-8"), passphrase, depth)
    return json.dumps(bundle, ensure_ascii=False)


def decode_text(envelope: str, passphrase: str) -> str:
    bundle = json.loads(envelope)
    return decode_bytes(bundle, passphrase).decode("utf-8")


def encode_python(source: str, passphrase: str, depth: int = 3) -> dict:
    """Compile and encrypt Python source as a marshaled code object."""
    code_object = compile(source, "<string>", "exec", optimize=2)
    return encode_bytes(marshal.dumps(code_object), passphrase, depth)


def decode_python(bundle: dict, passphrase: str) -> types.CodeType:
    """Decrypt a Python code object without executing it."""
    return marshal.loads(decode_bytes(bundle, passphrase))


def exec_python(bundle: dict, passphrase: str):
    """Execute a decrypted Python code object."""
    code_object = decode_python(bundle, passphrase)
    exec(code_object, {"__name__": "__main__"})
