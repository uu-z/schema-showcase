#!/usr/bin/env python3
"""Serve the built library in examples/ so the whole library can be browsed at http://localhost:8080."""
import functools, http.server, os, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "examples"


class Handler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path.split("?")[0] in ("/", "/index.html"):
            self.path = "/player.html"
        return super().do_GET()

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


if __name__ == "__main__":
    subprocess.run([sys.executable, str(ROOT / "scripts/build_workspace.py"), "--out", str(OUT)], check=True)
    port = int(os.environ.get("PORT", "8080"))
    http.server.ThreadingHTTPServer(("0.0.0.0", port), functools.partial(Handler, directory=str(OUT))).serve_forever()
