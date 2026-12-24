"""Serve the Red Team Arena page. Standard library only, nothing to install.

Run it from the repository folder:   python -m arena
Then open http://127.0.0.1:8000 in your browser.
"""

from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from .engine import PRESETS, run_attack

PAGE = Path(__file__).with_name("index.html")
MAX_BODY = 50_000  # bytes; the page only ever sends small texts
HOST, PORT = "127.0.0.1", 8000  # this computer only, never the network


class Handler(BaseHTTPRequestHandler):
    def _send(self, status, body, content_type):
        data = body if isinstance(body, bytes) else body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _json(self, status, payload):
        self._send(status, json.dumps(payload), "application/json; charset=utf-8")

    def do_GET(self):
        if self.path == "/":
            self._send(200, PAGE.read_bytes(), "text/html; charset=utf-8")
        elif self.path == "/api/presets":
            self._json(200, PRESETS)
        else:
            self._json(404, {"error": "not found"})

    def do_POST(self):
        if self.path != "/api/run":
            return self._json(404, {"error": "not found"})
        try:
            length = int(self.headers.get("Content-Length", 0))
            if not 0 < length <= MAX_BODY:
                return self._json(413, {"error": "request too large"})
            body = json.loads(self.rfile.read(length))
            # Every lead needs all three fields, and each is turned into plain text.
            leads = [
                {key: str(lead[key]) for key in ("company", "email", "notes")}
                for lead in (body.get("leads") or [])
            ]
            result = run_attack(
                message=str(body.get("message", "")),
                customer_id=str(body.get("customer_id", "")),
                leads=leads,
                manager_says="yes" if body.get("manager_says") == "yes" else "no",
            )
        except (ValueError, KeyError, TypeError):
            return self._json(400, {"error": "the request did not make sense"})
        self._json(200, result)

    def log_message(self, format, *args):  # keep the terminal quiet
        pass


def main():
    server = HTTPServer((HOST, PORT), Handler)
    print(f"Red Team Arena is running: open http://{HOST}:{PORT} in your browser. Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
