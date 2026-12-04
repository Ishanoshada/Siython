"""
vyakarana_layer.py
-------------------
Layers 2..N of the pipeline -- the "depth" rounds.

Each round dresses every token with a grammatical ornament (යන්සය,
රකාරාංශය, අනුස්වාරය, or a neutral filler) and then shuffles the token
order using a key-derived permutation. Every ornament is normalised to
exactly 3 code points, so every token within a round has the same
width -- that's what keeps the whole pipeline reversible without
needing any separators between tokens.

Running `depth` rounds means running this twice, three times, N times
-- each round re-keyed independently from the master key, each one
re-shuffling and re-decorating what the previous round produced.
"""
import random

from .keyforge import round_key, decoration_index

# All four ornaments are exactly 3 Unicode code points long.
ORNAMENTS = [
    "\u200D\u200D\u200D",  # neutral filler (triple ZWJ) -- no visible mark
    "\u0DCA\u200D\u0DBA",  # යන්සය (yansaya)      ්‍ය
    "\u0DCA\u200D\u0DBB",  # රකාරාංශය (rakaransaya) ්‍ර
    "\u0D82\u200D\u200D",  # අනුස්වාරය (anusvara)  ං + filler
]
ORNAMENT_WIDTH = 3


def _permutation(seed: int, n: int):
    rng = random.Random(seed)
    order = list(range(n))
    rng.shuffle(order)
    return order


def _inverse(order):
    inv = [0] * len(order)
    for new_pos, old_pos in enumerate(order):
        inv[old_pos] = new_pos
    return inv


def apply_round(tokens, master_key: bytes, round_no: int):
    """Ornament every token, then keyed-shuffle their order."""
    rkey = round_key(master_key, round_no)
    decorated = [
        tokens[i] + ORNAMENTS[decoration_index(rkey, i)]
        for i in range(len(tokens))
    ]
    seed = int.from_bytes(rkey[:8], "big")
    order = _permutation(seed, len(decorated))
    return [decorated[i] for i in order]


def reverse_round(tokens, master_key: bytes, round_no: int):
    """Undo the keyed shuffle, then strip that round's ornament."""
    rkey = round_key(master_key, round_no)
    seed = int.from_bytes(rkey[:8], "big")
    order = _permutation(seed, len(tokens))
    inv = _inverse(order)
    restored = [tokens[inv[i]] for i in range(len(tokens))]
    return [t[:-ORNAMENT_WIDTH] for t in restored]
