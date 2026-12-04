"""
hodiya_cipher.py
-----------------
Layer 1 of the pipeline: a bijective mapping between raw bytes (0-255)
and two-character Sinhala "syllables" built the same way real Sinhala
orthography builds an akshara -- a base consonant combined with a
dependent vowel sign.

    syllable(byte) = CONSONANTS[byte >> 3] + VOWEL_MARKS[byte & 0b111]

32 consonants x 8 vowel signs = 256 syllables, one per byte value,
fully reversible.
"""
from .alphabet import CONSONANTS, VOWEL_MARKS

_BYTE_TO_SYLLABLE = {
    b: CONSONANTS[b >> 3] + VOWEL_MARKS[b & 0b111]
    for b in range(256)
}
_SYLLABLE_TO_BYTE = {v: k for k, v in _BYTE_TO_SYLLABLE.items()}

SYLLABLE_WIDTH = 2  # every syllable is exactly 2 code points wide


def byte_to_syllable(b: int) -> str:
    return _BYTE_TO_SYLLABLE[b]


def syllable_to_byte(s: str) -> int:
    return _SYLLABLE_TO_BYTE[s]


def bytes_to_syllables(data: bytes) -> list:
    """Encode raw bytes into a list of 2-char Sinhala syllable tokens."""
    return [_BYTE_TO_SYLLABLE[b] for b in data]


def syllables_to_bytes(tokens) -> bytes:
    """Decode a list of 2-char Sinhala syllable tokens back into bytes."""
    return bytes(_SYLLABLE_TO_BYTE[t] for t in tokens)
