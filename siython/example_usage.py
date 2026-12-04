"""Run with: python -m siython.example_usage"""
import json
import os
import sys
import tempfile

import siython as sc
from cryptography.exceptions import InvalidTag


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    passphrase = "correct-horse-battery"
    message = "Hello, world!"
    envelope = sc.encode_text(message, passphrase, depth=3)
    bundle = json.loads(envelope)
    restored = sc.decode_text(envelope, passphrase)
    print("Mode:", bundle["mode"])
    print("Decrypted text:", restored)
    assert restored == message

    with tempfile.TemporaryDirectory() as directory:
        file_in = os.path.join(directory, "message.txt")
        file_encrypted = os.path.join(directory, "message.sinh")
        file_out = os.path.join(directory, "message-restored.txt")
        with open(file_in, "w", encoding="utf-8") as source:
            source.write(message)

        sc.encode_file(file_in, file_encrypted, passphrase)
        sc.decode_file(file_encrypted, file_out, passphrase)
        with open(file_out, "r", encoding="utf-8") as restored_file:
            assert restored_file.read() == message
        print("File round trip: passed")

    try:
        sc.decode_text(envelope, "wrong-password")
    except InvalidTag:
        print("Wrong passphrase rejected by AES-GCM authentication")
    else:
        raise AssertionError("Wrong passphrase unexpectedly authenticated")


if __name__ == "__main__":
    main()
