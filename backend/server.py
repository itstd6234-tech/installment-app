"""خادم المنظومة: يقدّم الواجهة ويوفّر الـ API."""
import hmac
import json
import secrets
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

import db

SESSIONS = {}  # token -> user id


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(db.ROOT / "frontend"), **kwargs)

    def send_json(self, data, status=200):
        body = json.dumps(data, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def read_json(self):
        try:
            length = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(length) or b"{}")
            return data if isinstance(data, dict) else {}
        except ValueError:
            return {}

    def logged_in(self):
        token = self.headers.get("Authorization", "").removeprefix("Bearer ")
        return token in SESSIONS

    def query(self, sql, args=()):
        conn = db.connect()
        try:
            with conn:
                return [dict(row) for row in conn.execute(sql, args)]
        finally:
            conn.close()

    def do_GET(self):
        if not self.path.startswith("/api/"):
            return super().do_GET()
        if not self.logged_in():
            return self.send_json({"error": "سجّل الدخول أولاً"}, 401)
        if self.path == "/api/customers":
            return self.send_json(self.query("SELECT * FROM customers ORDER BY id"))
        if self.path == "/api/products":
            return self.send_json(self.query("SELECT * FROM products ORDER BY id"))
        self.send_json({"error": "المسار غير موجود"}, 404)

    def do_POST(self):
        data = self.read_json()
        if self.path == "/api/login":
            return self.login(data)
        if not self.logged_in():
            return self.send_json({"error": "سجّل الدخول أولاً"}, 401)
        if self.path == "/api/customers":
            name = str(data.get("name", "")).strip()
            phone = str(data.get("phone", "")).strip()
            if not name or not phone:
                return self.send_json({"error": "الاسم والهاتف مطلوبان"}, 400)
            self.query("INSERT INTO customers(name, phone) VALUES (?,?)", (name, phone))
            return self.send_json({"message": "تم حفظ العميل"}, 201)
        self.send_json({"error": "المسار غير موجود"}, 404)

    def login(self, data):
        rows = self.query("SELECT * FROM users WHERE username = ?", (str(data.get("username", "")),))
        password = str(data.get("password", ""))
        if rows and hmac.compare_digest(db.hash_password(password, rows[0]["salt"]), rows[0]["password_hash"]):
            token = secrets.token_hex(16)
            SESSIONS[token] = rows[0]["id"]
            return self.send_json({"token": token, "role": rows[0]["role"]})
        self.send_json({"error": "اسم المستخدم أو كلمة المرور غير صحيحة"}, 401)


if __name__ == "__main__":
    db.init_db()
    print("المنظومة تعمل على http://127.0.0.1:8000")
    ThreadingHTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
