"""The page and one JSON address, /api/day?date=YYYY-MM-DD."""
import json
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

PAGE = Path(__file__).with_name("page.html")


def make_server(host, port, store, state):
    """state = {'room', 'demo', 'latest', 'message'}; the reader thread keeps it up to date."""

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            url = urlsplit(self.path)
            if url.path == "/":
                self.reply(200, "text/html; charset=utf-8", PAGE.read_bytes())
            elif url.path == "/api/day":
                date = parse_qs(url.query).get("date", [time.strftime("%Y-%m-%d")])[0]
                try:
                    points = store.day(date)
                except (ValueError, OverflowError):
                    self.reply(400, "text/plain; charset=utf-8", "date=YYYY-MM-DD".encode())
                    return
                body = json.dumps({**state, "now": int(time.time()), "date": date, "points": points}, ensure_ascii=False)
                self.reply(200, "application/json; charset=utf-8", body.encode())
            else:
                self.reply(404, "text/plain; charset=utf-8", b"not found")

        def reply(self, code, kind, body):
            self.send_response(code)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    return ThreadingHTTPServer((host, port), Handler)
