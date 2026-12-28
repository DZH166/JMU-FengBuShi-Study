import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

from grades import find_grade

FORM_TYPE = "application/x-www-form-urlencoded"


class GradeHandler(BaseHTTPRequestHandler):
    def send_json(self, status, result):
        data = json.dumps(result, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def answer(self, path, query):
        if path != "/grade":
            self.send_json(404, {"error": "unknown path"})
            return
        fields = parse_qs(query, keep_blank_values=True)
        student_ids = fields.get("student_id", [])
        if len(student_ids) != 1 or not student_ids[0].strip():
            self.send_json(400, {"error": "student_id is required"})
            return
        result = find_grade(student_ids[0])
        self.send_json(200 if result["found"] else 404, result)

    def do_GET(self):
        target = urlsplit(self.path)
        self.answer(target.path, target.query)

    def do_POST(self):
        if self.headers.get_content_type() != FORM_TYPE:
            self.send_json(415, {"error": "form data required"})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 <= length <= 1024:
                raise ValueError("invalid body length")
            fields = self.rfile.read(length).decode("utf-8")
        except (ValueError, UnicodeDecodeError):
            self.send_json(400, {"error": "invalid request body"})
            return
        self.answer(urlsplit(self.path).path, fields)

    def log_message(self, format, *args):
        pass


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", 8611), GradeHandler) as server:
        print("HTTP server ready at http://127.0.0.1:8611/grade", flush=True)
        server.serve_forever()
