# siython

`siython` encrypts text, files, and Python scripts with **AES-256-GCM**, then
represents the ciphertext as Sinhala-script payloads using the hodiya
(**හෝඩිය**) and grammatical ornamentation (**ව්‍යාකරණ**). Encrypted Python
scripts can be run with `python-run` without saving the decrypted source.
A passphrase is required to encrypt and decrypt.

## Install

For normal use, install the published package from PyPI:

```console
pip install siython
```

To clone the repository and install an editable copy for development:

```console
git clone https://github.com/ishanoshada/siython.git
cd siython
pip install -e .
```

To install from an existing local checkout without editable mode, run this
from the project directory:

```console
pip install .
```

Editable mode is useful when developing `siython`. Both installation methods
provide the `siython` CLI and install its AES-GCM dependency.

## Release publishing

Publishing a GitHub Release runs the workflow in
[`.github/workflows/publish.yml`](.github/workflows/publish.yml). It tests
Python 3.10 through 3.13, builds and checks the package, then publishes to
PyPI using trusted publishing. Configure this repository as a PyPI trusted
publisher before publishing a release.

## Python examples

### Encrypt and decrypt text

```python
import siython

message = "Hello, world!"
passphrase = "correct-horse-battery-staple"

envelope = siython.encode_text(message, passphrase=passphrase)
restored = siython.decode_text(envelope, passphrase=passphrase)

assert restored == message
print(restored)
```

`encode_text` returns a JSON string containing the Sinhala payload and the
metadata needed for decryption.

### Encrypt and decrypt files

Files are encrypted as bytes, so this also works with images, archives, and
other binary files:

```python
import siython

passphrase = "a-strong-file-passphrase"

siython.encode_file(
    "photo.jpg",
    "photo.sinh",
    passphrase=passphrase,
    depth=3,
)
siython.decode_file(
    "photo.sinh",
    "photo-restored.jpg",
    passphrase=passphrase,
)
```

### Encrypt and decrypt bytes

```python
import siython

passphrase = "bytes-demo-passphrase"
bundle = siython.encode_bytes(b"\x00binary data\xff", passphrase)
restored = siython.decode_bytes(bundle, passphrase)

assert restored == b"\x00binary data\xff"
```

## Command-line examples

Show available commands and options:

```console
siython --help
siython encode-text --help
```

If `siython` is not on `PATH`, use `python -m siython.cli` in its place.

### Python source

`python-encode` compiles a Python source file and encrypts the resulting code
object. `python-run` decrypts and executes the encrypted script. Only run
scripts you trust.

New `.sinh` files created by `encode-file` and `python-encode` use
Sinhala-script syllables in their wrapper, so opening one directly will not
show the JSON fields as readable text. This wrapper only changes the file's
appearance; AES-256-GCM encrypts the contents. The commands also support
existing JSON files and Python files made with the earlier Base85 wrapper.

```console
siython python-encode "examples/python-example.py" "examples/python-example.sinh" -p mypass
siython python-run "examples/python-example.sinh" -p mypass
```

### Text

Encrypt text with `-p` (or `--passphrase`):

```console
siython encode-text "Hello, world!" -p mypass
```

Pipe an envelope directly into `decode-text`; `-` tells it to read the
envelope from standard input:

```console
siython encode-text "Hello, world!" -p mypass | siython decode-text - -p mypass
```

For Sinhala output in PowerShell, configure UTF-8 before using the pipeline:

```powershell
$utf8 = New-Object System.Text.UTF8Encoding $false
$OutputEncoding = $utf8
[Console]::OutputEncoding = $utf8

siython encode-text "Hello, world!" -p mypass | siython decode-text - -p mypass
```

### Files

```console
siython encode-file "examples/file-example.png" "examples/file-example.sinh" -p mypass
siython decode-file "examples/file-example.sinh" "file-example-restored.png" -p mypass
```

Add `-d 4` to encoding commands to use four Sinhala ornamentation and shuffle
rounds.

### Encryption status

```console
siython security-status
```

This reports the active AES-256-GCM authenticated-encryption mode.

## Envelope format and options

New envelopes use format version `3` and mode `aes-256-gcm`. A fresh random
salt and nonce are generated for every envelope. The payload is authenticated
and encrypted before it is represented in Sinhala script. Only version 3
envelopes are supported; earlier format versions are rejected.

- `-p`, `--passphrase`: required for every encode and decode operation.
- `-d`, `--depth`: number of Sinhala ornamentation and shuffle rounds
  (default: `3`; must be at least `1`). This changes representation, not the
  AES security level.

## Security notes

- AES-256-GCM provides authenticated encryption. If a password is wrong or
  the encrypted envelope has been altered, decryption fails authentication.
- A random salt and PBKDF2-HMAC-SHA256 (600,000 iterations) derive the AES key
  from the passphrase. The salt and nonce are stored in the envelope; they are
  not secret.
- Use a strong, unique passphrase and keep it safe. There is no password
  recovery. Anyone with both the envelope and passphrase can decrypt it.
- The Sinhala representation is an encoding layer, not an additional
  security boundary.
- `python-run` executes the decrypted Python code. Only run files you trust.

## Tests

Run the test suite from the project directory:

```console
python -m unittest discover -s tests -v
```

![Views](https://dynamic-repo-badges.vercel.app/svg/count/7/Repository%20Views/siython)

