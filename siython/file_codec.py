"""
file_codec.py
---------------
Applies the full depth_pipeline to raw file bytes (text, images, any
binary) and stores the result as a JSON envelope (a ".sinh" file)
containing metadata plus the Sinhala-script payload.

File contents are treated as opaque bytes and encrypted/decrypted without
executing, importing, or interpreting them.
"""
import json

from . import depth_pipeline as dp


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
    bundle["original_name"] = in_path.rsplit("/", 1)[-1]
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(bundle, f, ensure_ascii=False, indent=2)


def decode_file(in_path: str, out_path: str, passphrase: str):
    with open(in_path, "r", encoding="utf-8") as f:
        bundle = json.load(f)
    data = dp.decode_bytes(bundle, passphrase)
    with open(out_path, "wb") as f:
        f.write(data)
