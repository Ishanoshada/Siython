import contextlib
import base64
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from siython import depth_pipeline
from siython.envelope_format import deserialize_bundle
from siython.cli import main


class PythonCliTests(unittest.TestCase):
    passphrase = "correct-horse-battery"

    def run_cli(self, *args):
        output = io.StringIO()
        with patch.object(sys, "argv", ["siython", *args]):
            with contextlib.redirect_stdout(output):
                main()
        return output.getvalue()

    def test_python_encode_wraps_envelope_and_python_run_executes_it(self):
        with tempfile.TemporaryDirectory() as directory:
            source_path = Path(directory) / "app.py"
            encrypted_path = Path(directory) / "app.sinh"
            source_path.write_text("print('script ran')\n", encoding="utf-8")

            self.run_cli(
                "python-encode",
                str(source_path),
                str(encrypted_path),
                "-p",
                self.passphrase,
            )

            contents = encrypted_path.read_text(encoding="utf-8")
            self.assertTrue(contents.startswith("SIYTHON-3-SINHALA\n"))
            self.assertNotIn('"salt"', contents)
            self.assertTrue(any("\u0d80" <= char <= "\u0dff" for char in contents))
            self.assertEqual(
                self.run_cli("python-run", str(encrypted_path), "-p", self.passphrase),
                "script ran\n",
            )

    def test_encode_file_uses_sinhala_wrapper_and_decode_restores_bytes(self):
        data = b"\x89PNG\r\n\x1a\n\x00\xffbinary image data"

        with tempfile.TemporaryDirectory() as directory:
            source_path = Path(directory) / "sample.png"
            encrypted_path = Path(directory) / "sample.sinh"
            restored_path = Path(directory) / "restored.png"
            source_path.write_bytes(data)

            self.run_cli(
                "encode-file",
                str(source_path),
                str(encrypted_path),
                "-p",
                self.passphrase,
            )

            contents = encrypted_path.read_text(encoding="utf-8")
            self.assertTrue(contents.startswith("SIYTHON-3-SINHALA\n"))
            self.assertNotIn('"salt"', contents)
            self.assertNotIn(str(source_path), contents)
            self.assertTrue(any("\u0d80" <= char <= "\u0dff" for char in contents))
            self.assertEqual(
                deserialize_bundle(contents)["original_name"],
                "sample.png",
            )

            self.run_cli(
                "decode-file",
                str(encrypted_path),
                str(restored_path),
                "-p",
                self.passphrase,
            )
            self.assertEqual(restored_path.read_bytes(), data)

    def test_decode_file_accepts_legacy_json_envelope(self):
        data = b"\x00legacy binary file\xff"
        bundle = depth_pipeline.encode_bytes(data, self.passphrase)

        with tempfile.TemporaryDirectory() as directory:
            encrypted_path = Path(directory) / "legacy.sinh"
            restored_path = Path(directory) / "restored.bin"
            encrypted_path.write_text(json.dumps(bundle), encoding="utf-8")

            self.run_cli(
                "decode-file",
                str(encrypted_path),
                str(restored_path),
                "-p",
                self.passphrase,
            )
            self.assertEqual(restored_path.read_bytes(), data)

    def test_python_run_accepts_previous_base85_wrapper(self):
        bundle = depth_pipeline.encode_python(
            "print('wrapped legacy script ran')\n",
            self.passphrase,
        )
        serialized = json.dumps(
            bundle, ensure_ascii=False, separators=(",", ":")
        ).encode("utf-8")
        wrapped = base64.b85encode(serialized).decode("ascii")

        with tempfile.TemporaryDirectory() as directory:
            encrypted_path = Path(directory) / "legacy-wrapped.sinh"
            encrypted_path.write_text(
                "SIYTHON-PYTHON-3\n" + wrapped + "\n",
                encoding="ascii",
            )

            self.assertEqual(
                self.run_cli("python-run", str(encrypted_path), "-p", self.passphrase),
                "wrapped legacy script ran\n",
            )

    def test_python_run_accepts_legacy_json_envelope(self):
        bundle = depth_pipeline.encode_python(
            "print('legacy script ran')\n",
            self.passphrase,
        )

        with tempfile.TemporaryDirectory() as directory:
            encrypted_path = Path(directory) / "legacy.sinh"
            encrypted_path.write_text(json.dumps(bundle), encoding="utf-8")

            self.assertEqual(
                self.run_cli("python-run", str(encrypted_path), "-p", self.passphrase),
                "legacy script ran\n",
            )


if __name__ == "__main__":
    unittest.main()
