#!/usr/bin/env python3
"""Serve the site locally the way the Worker does: static files, plus /audio/<key> from the
public edition with byte ranges. Run site/generate.py first.

    python3 site/serve_local.py [PORT]    # default 8791
"""
from __future__ import annotations

import json
import re
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

SITE = Path(__file__).resolve().parent
UPLOADS = json.loads((SITE / "uploads.json").read_text())


class Handler(SimpleHTTPRequestHandler):
    def do_GET(self) -> None:  # noqa: N802 (http.server naming)
        if self.path.startswith("/audio/"):
            return self.audio(send_body=True)
        return super().do_GET()

    def do_HEAD(self) -> None:  # noqa: N802
        if self.path.startswith("/audio/"):
            return self.audio(send_body=False)
        return super().do_HEAD()

    def audio(self, send_body: bool) -> None:
        local = UPLOADS.get(self.path[len("/audio/"):])
        if not local:
            self.send_error(404)
            return
        size = Path(local).stat().st_size
        start, end, status = 0, size - 1, 200
        match = re.match(r"bytes=(\d*)-(\d*)$", self.headers.get("Range", ""))
        if match and (match[1] or match[2]):
            if match[1]:
                start = int(match[1])
                end = min(int(match[2]), size - 1) if match[2] else size - 1
            else:
                start = max(0, size - int(match[2]))
            status = 206
        self.send_response(status)
        self.send_header("Content-Type", "audio/mpeg")
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(end - start + 1))
        if status == 206:
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.end_headers()
        if send_body:
            with open(local, "rb") as f:
                f.seek(start)
                remaining = end - start + 1
                while remaining > 0 and (chunk := f.read(min(1 << 16, remaining))):
                    try:
                        self.wfile.write(chunk)
                    except (BrokenPipeError, ConnectionResetError):
                        return
                    remaining -= len(chunk)


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8791
    server = ThreadingHTTPServer(("127.0.0.1", port), partial(Handler, directory=str(SITE / "public")))
    print(f"http://127.0.0.1:{port}/", flush=True)
    server.serve_forever()
