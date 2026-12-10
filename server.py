import http.server
import socketserver
import os
import urllib.request
import urllib.error

PORT = int(os.environ.get("PORT", 8080))
DIRECTORY = os.path.join(os.path.dirname(os.path.abspath(__file__)), "webapp")
AI_ANTIGRAVITY_URL = os.environ.get("AI_ANTIGRAVITY_URL", "http://127.0.0.1:2001").rstrip("/")


class ThreadingHTTPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True


class MiniAppHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIRECTORY, **kwargs)

    def end_headers(self):
        # Telegram WebView eski HTML/JS ni keshlab olmasligi uchun
        if self.path == "/" or self.path.endswith(".html"):
            self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(204)
        self.end_headers()

    def _proxy_to_ai(self, method: str):
        target_url = f"{AI_ANTIGRAVITY_URL}{self.path}"
        content_len = int(self.headers.get("Content-Length", 0) or 0)
        body = self.rfile.read(content_len) if content_len > 0 else None

        fwd_headers = {}
        if self.headers.get("Content-Type"):
            fwd_headers["Content-Type"] = self.headers["Content-Type"]
        if self.headers.get("Accept"):
            fwd_headers["Accept"] = self.headers["Accept"]

        req = urllib.request.Request(target_url, data=body, headers=fwd_headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=45) as resp:
                resp_body = resp.read()
                self.send_response(resp.status)
                ctype = resp.headers.get("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Type", ctype)
                self.send_header("Content-Length", str(len(resp_body)))
                self.end_headers()
                self.wfile.write(resp_body)
        except urllib.error.HTTPError as he:
            err_body = he.read()
            self.send_response(he.code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(err_body)))
            self.end_headers()
            self.wfile.write(err_body)
        except Exception as e:
            err_json = ('{"status":"error","detail":"AI Antigravity serveriga ulanib bo\'lmadi: ' + str(e).replace('"', "'") + '"}').encode("utf-8")
            self.send_response(502)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(err_json)))
            self.end_headers()
            self.wfile.write(err_json)

    def do_GET(self):
        if self.path.startswith("/api/"):
            self._proxy_to_ai("GET")
            return
        super().do_GET()

    def do_POST(self):
        if self.path.startswith("/api/"):
            self._proxy_to_ai("POST")
            return
        self.send_error(405, "Method Not Allowed")


if __name__ == "__main__":
    with ThreadingHTTPServer(("", PORT), MiniAppHandler) as httpd:
        print(f"Mini App serveri ishga tushdi: http://localhost:{PORT}")
        print(f"AI Antigravity proxy manzili: {AI_ANTIGRAVITY_URL}")
        print("To'xtatish uchun: Ctrl + C")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nServer to'xtatildi.")
