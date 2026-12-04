"""Command-line interface for AES-256-GCM encrypted Sinhala envelopes."""
import argparse
import base64
import json
import sys

from cryptography.exceptions import InvalidTag

from . import depth_pipeline as dp
from . import file_codec as fc
from . import hodiya_cipher as hc

PYTHON_ENVELOPE_PREFIX = "SIYTHON-PYTHON-3-SINHALA\n"
LEGACY_PYTHON_ENVELOPE_PREFIX = "SIYTHON-PYTHON-3\n"


def _add_passphrase_argument(parser):
    parser.add_argument("-p", "--passphrase", required=True)


def _decrypt_or_error(parser, operation, *args):
    try:
        return operation(*args)
    except InvalidTag:
        parser.error("decryption failed: wrong passphrase or modified envelope")


def _write_python_bundle(path, bundle):
    serialized = json.dumps(bundle, ensure_ascii=False, separators=(",", ":"))
    encoded = "".join(hc.bytes_to_syllables(serialized.encode("utf-8")))
    with open(path, "w", encoding="utf-8") as output_file:
        output_file.write(PYTHON_ENVELOPE_PREFIX)
        output_file.write(encoded)
        output_file.write("\n")


def _read_python_bundle(path):
    with open(path, "r", encoding="utf-8") as input_file:
        contents = input_file.read()

    if contents.startswith(PYTHON_ENVELOPE_PREFIX):
        encoded = contents[len(PYTHON_ENVELOPE_PREFIX):].strip()
        if len(encoded) % hc.SYLLABLE_WIDTH:
            raise ValueError("Malformed Sinhala Python envelope.")
        tokens = [
            encoded[index:index + hc.SYLLABLE_WIDTH]
            for index in range(0, len(encoded), hc.SYLLABLE_WIDTH)
        ]
        try:
            serialized = hc.syllables_to_bytes(tokens).decode("utf-8")
        except (KeyError, UnicodeDecodeError) as error:
            raise ValueError("Malformed Sinhala Python envelope.") from error
        return json.loads(serialized)

    if contents.startswith(LEGACY_PYTHON_ENVELOPE_PREFIX):
        encoded = contents[len(LEGACY_PYTHON_ENVELOPE_PREFIX):].strip()
        serialized = base64.b85decode(encoded.encode("ascii")).decode("utf-8")
        return json.loads(serialized)

    return json.loads(contents)


def main():
    parser = argparse.ArgumentParser(prog="siython")
    sub = parser.add_subparsers(dest="cmd", required=True)

    encode_text = sub.add_parser("encode-text", help="Encrypt text")
    encode_text.add_argument("text")
    _add_passphrase_argument(encode_text)
    encode_text.add_argument("-d", "--depth", type=int, default=3)

    decode_text = sub.add_parser("decode-text", help="Authenticate and decrypt text")
    decode_text.add_argument("envelope", help="JSON envelope, or '-' to read it from stdin")
    _add_passphrase_argument(decode_text)

    encode_file = sub.add_parser("encode-file", help="Encrypt a file")
    encode_file.add_argument("in_path")
    encode_file.add_argument("out_path")
    _add_passphrase_argument(encode_file)
    encode_file.add_argument("-d", "--depth", type=int, default=3)

    decode_file = sub.add_parser("decode-file", help="Authenticate and decrypt a file")
    decode_file.add_argument("in_path")
    decode_file.add_argument("out_path")
    _add_passphrase_argument(decode_file)

    python_encode = sub.add_parser(
        "python-encode", help="Compile and encrypt a Python source file"
    )
    python_encode.add_argument("in_path", help="Input .py file")
    python_encode.add_argument("out_path", help="Output .sinh file")
    _add_passphrase_argument(python_encode)
    python_encode.add_argument("-d", "--depth", type=int, default=3)

    python_run = sub.add_parser(
        "python-run", help="Decrypt and execute a Python code object"
    )
    python_run.add_argument("in_path", help="Encrypted .sinh file")
    _add_passphrase_argument(python_run)

    sub.add_parser("security-status", help="Show the active encryption")

    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    if args.cmd == "security-status":
        print(f"Encryption: {dp.encoding_status()['mode']}")
    else:
        if args.cmd == "encode-text":
            print(dp.encode_text(args.text, args.passphrase, args.depth))
        elif args.cmd == "decode-text":
            if args.envelope == "-":
                if hasattr(sys.stdin, "reconfigure"):
                    sys.stdin.reconfigure(encoding="utf-8")
                envelope = sys.stdin.read()
            else:
                envelope = args.envelope
            print(_decrypt_or_error(parser, dp.decode_text, envelope, args.passphrase))
        elif args.cmd == "encode-file":
            fc.encode_file(args.in_path, args.out_path, args.passphrase, args.depth)
            print(f"wrote {args.out_path}")
        elif args.cmd == "decode-file":
            _decrypt_or_error(
                parser, fc.decode_file, args.in_path, args.out_path, args.passphrase
            )
            print(f"wrote {args.out_path}")
        elif args.cmd == "python-encode":
            with open(args.in_path, "r", encoding="utf-8") as source_file:
                source = source_file.read()
            bundle = dp.encode_python(source, args.passphrase, args.depth)
            _write_python_bundle(args.out_path, bundle)
            print(f"wrote {args.out_path}")
        elif args.cmd == "python-run":
            bundle = _read_python_bundle(args.in_path)
            _decrypt_or_error(parser, dp.exec_python, bundle, args.passphrase)


if __name__ == "__main__":
    sys.exit(main())
