import unittest
import os
import sys

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from modules import database, auth, utils

class TestModules(unittest.TestCase):
    def setUp(self):
        # Use a temporary DB for testing (or just ensure init_db works)
        # For simplicity in this env, we rely on the main DB but careful not to break data
        # Ideally we'd patch the DB path.
        pass

    def test_text_cleaning(self):
        raw = "Hello   world! \n New   Line."
        cleaned = utils.clean_text(raw)
        self.assertEqual(cleaned, "Hello world! New Line.")

    def test_hashing(self):
        password = "secret_password"
        hashed = auth.hash_password(password)
        self.assertTrue(auth.check_password(password, hashed))
        self.assertFalse(auth.check_password("wrong", hashed))

    def test_chunking(self):
        from modules import summarizer
        text = "word " * 1000
        chunks = summarizer.chunk_text(text, max_chunk_tokens=100, overlap=10)
        self.assertTrue(len(chunks) > 1)

if __name__ == "__main__":
    unittest.main()
