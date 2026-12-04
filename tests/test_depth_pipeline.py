import base64
import contextlib
import io
import json
import unittest

from cryptography.exceptions import InvalidTag

from siython import depth_pipeline


class DepthPipelineTests(unittest.TestCase):
    def setUp(self):
        self.passphrase = "correct-horse-battery"

    def test_aes_gcm_envelope_round_trip(self):
        text = "Hello, world!"
        envelope = depth_pipeline.encode_text(text, self.passphrase, depth=2)
        bundle = json.loads(envelope)

        self.assertEqual(bundle["v"], 3)
        self.assertEqual(bundle["mode"], "aes-256-gcm")
        self.assertEqual(depth_pipeline.decode_text(envelope, self.passphrase), text)

    def test_wrong_passphrase_fails_authentication(self):
        envelope = depth_pipeline.encode_text("secret", self.passphrase)

        with self.assertRaises(InvalidTag):
            depth_pipeline.decode_text(envelope, "wrong-password")

    def test_tampered_salt_fails_authentication(self):
        bundle = json.loads(depth_pipeline.encode_text("secret", self.passphrase))
        bundle["salt"] = base64.b64encode(bytes(16)).decode("ascii")

        with self.assertRaises(InvalidTag):
            depth_pipeline.decode_bytes(bundle, self.passphrase)

    def test_rejects_non_v3_envelopes(self):
        with self.assertRaisesRegex(ValueError, "expected 3"):
            depth_pipeline.decode_bytes({"v": 2}, self.passphrase)

    def test_rejects_empty_passphrase(self):
        with self.assertRaisesRegex(ValueError, "non-empty"):
            depth_pipeline.encode_bytes(b"data", "")

    def test_rejects_invalid_depth(self):
        with self.assertRaisesRegex(ValueError, "depth"):
            depth_pipeline.encode_bytes(b"data", self.passphrase, depth=0)

    def test_exec_python_runs_decrypted_code(self):
        bundle = depth_pipeline.encode_python(
            "if __name__ == '__main__':\n    print('script ran')",
            self.passphrase,
        )
        output = io.StringIO()

        with contextlib.redirect_stdout(output):
            depth_pipeline.exec_python(bundle, self.passphrase)

        self.assertEqual(output.getvalue(), "script ran\n")


if __name__ == "__main__":
    unittest.main()
