"""
alphabet.py
------------
Core Sinhala hodiya (හෝඩිය) building blocks used by the cipher.

CONSONANTS  -- 32 base consonant letters (ව්‍යඤ්ජනාක්ෂර), enough to
               address with exactly 5 bits.
VOWEL_MARKS -- 8 dependent vowel signs (පිලි), including hal kirima
               (්) standing in for "no vowel", enough for 3 bits.

32 * 8 = 256 -> exactly one byte, mapped bijectively in hodiya_cipher.py,
the same way real Sinhala orthography builds an akshara by combining a
base consonant with a dependent vowel sign.
"""

CONSONANTS = [
    "ක", "ඛ", "ග", "ඝ", "ඞ",
    "ච", "ඡ", "ජ", "ඣ", "ඤ",
    "ට", "ඨ", "ඩ", "ඪ", "ණ",
    "ත", "ථ", "ද", "ධ", "න",
    "ප", "ඵ", "බ", "භ", "ම",
    "ය", "ර", "ල", "ව",
    "ශ", "ෂ", "ස",
]

VOWEL_MARKS = [
    "\u0DCA",  # ් hal kirima  -- "no vowel" slot
    "\u0DCF",  # ා aa
    "\u0DD0",  # ැ ae
    "\u0DD1",  # ෑ aae
    "\u0DD2",  # ි i
    "\u0DD3",  # ී ii
    "\u0DD4",  # ු u
    "\u0DD6",  # ූ uu
]

assert len(CONSONANTS) == 32, "need exactly 32 consonants (5 bits)"
assert len(VOWEL_MARKS) == 8, "need exactly 8 vowel marks (3 bits)"
