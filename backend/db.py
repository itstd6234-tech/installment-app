"""الاتصال بقاعدة البيانات وإنشاؤها أول مرة."""
import hashlib
import os
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database" / "app.db"


def hash_password(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 100_000).hex()


def connect(path=DB_PATH):
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(path=DB_PATH):
    conn = connect(path)
    conn.executescript((ROOT / "database" / "schema.sql").read_text(encoding="utf-8"))
    if not conn.execute("SELECT 1 FROM users").fetchone():
        salt = os.urandom(16).hex()
        # حساب تجريبي للتطوير فقط
        conn.execute("INSERT INTO users(username, password_hash, salt, role) VALUES (?,?,?,?)",
                     ("admin", hash_password("admin123", salt), salt, "admin"))
        conn.executemany("INSERT INTO products(name, price, stock) VALUES (?,?,?)",
                         [("ثلاجة", 1000, 5), ("غسالة", 1500, 2), ("تلفاز", 900, 4)])
    conn.commit()
    conn.close()
