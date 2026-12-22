import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))
import db


class DatabaseTest(unittest.TestCase):
    def test_init_creates_admin_with_hashed_password(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "test.db"
            db.init_db(path)
            conn = db.connect(path)
            user = conn.execute("SELECT * FROM users").fetchone()
            conn.close()
            self.assertEqual(user["username"], "admin")
            self.assertNotEqual(user["password_hash"], "admin123")


if __name__ == "__main__":
    unittest.main()
