"""Serialization for opaque-looking Sinhala-script envelope files."""
import base64
import json

from . import hodiya_cipher as hc

SINHALA_ENVELOPE_PREFIX = "SIYTHON-3-SINHALA\n"
LEGACY_PYTHON_SINHALA_PREFIX = "SIYTHON-PYTHON-3-SINHALA\n"
LEGACY_PYTHON_BASE85_PREFIX = "SIYTHON-PYTHON-3\n"


def serialize_bundle(bundle: dict) -> str:
    serialized = json.dumps(bundle, ensure_ascii=False, separators=(",", ":"))
    encoded = "".join(hc.bytes_to_syllables(serialized.encode("utf-8")))
    return f"{SINHALA_ENVELOPE_PREFIX}{encoded}\n"


def deserialize_bundle(contents: str) -> dict:
    if contents.startswith(SINHALA_ENVELOPE_PREFIX):
        prefix = SINHALA_ENVELOPE_PREFIX
    elif contents.startswith(LEGACY_PYTHON_SINHALA_PREFIX):
        prefix = LEGACY_PYTHON_SINHALA_PREFIX
    else:
        prefix = None

    if prefix is not None:
        encoded = contents[len(prefix):].strip()
        if len(encoded) % hc.SYLLABLE_WIDTH:
            raise ValueError("Malformed Sinhala envelope.")
        tokens = [
            encoded[index:index + hc.SYLLABLE_WIDTH]
            for index in range(0, len(encoded), hc.SYLLABLE_WIDTH)
        ]
        try:
            serialized = hc.syllables_to_bytes(tokens).decode("utf-8")
        except (KeyError, UnicodeDecodeError) as error:
            raise ValueError("Malformed Sinhala envelope.") from error
        return json.loads(serialized)

    if contents.startswith(LEGACY_PYTHON_BASE85_PREFIX):
        encoded = contents[len(LEGACY_PYTHON_BASE85_PREFIX):].strip()
        serialized = base64.b85decode(encoded.encode("ascii")).decode("utf-8")
        return json.loads(serialized)

    return json.loads(contents)
