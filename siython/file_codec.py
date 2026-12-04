"""Encrypt and decrypt arbitrary files using Sinhala-script envelopes.

File contents are treated as opaque bytes and encrypted/decrypted without
executing, importing, or interpreting them.
"""
import os

from . import depth_pipeline as dp
from . import envelope_format as ef


def encode_file(
    in_path: str,
    out_path: str,
    passphrase: str,
    depth: int = 3,
):
    with open(in_path, "rb") as f:
        data = f.read()
    bundle = dp.encode_bytes(
        data,
        passphrase,
        depth,
    )
    bundle["original_name"] = os.path.basename(in_path)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(ef.serialize_bundle(bundle))


def decode_file(in_path: str, out_path: str, passphrase: str):
    with open(in_path, "r", encoding="utf-8") as f:
        bundle = ef.deserialize_bundle(f.read())
    data = dp.decode_bytes(bundle, passphrase)
    with open(out_path, "wb") as f:
        f.write(data)
