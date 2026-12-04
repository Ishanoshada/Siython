import unittest

from siython.keyforge import derive_key, new_salt


class KeyDerivationTests(unittest.TestCase):
    def test_derives_a_256_bit_key(self):
        key = derive_key("correct horse battery staple", new_salt())
        self.assertEqual(len(key), 32)

    def test_random_salt_produces_a_different_key(self):
        passphrase = "correct horse battery staple"
        self.assertNotEqual(
            derive_key(passphrase, new_salt()),
            derive_key(passphrase, new_salt()),
        )

    def test_rejects_empty_passphrase(self):
        with self.assertRaisesRegex(ValueError, "non-empty"):
            derive_key("", new_salt())


if __name__ == "__main__":
    unittest.main()
