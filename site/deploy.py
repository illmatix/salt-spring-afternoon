#!/usr/bin/env python3
"""Publish the public edition to saltspring.chadpayne.ca.

    python3 site/deploy.py [--check-only]

1. site/generate.py: catalog.json, feed.xml, chapters/ (from program/public/catalog.json)
2. Upload any afternoon not yet in the R2 bucket (keys carry a content hash)
3. wrangler deploy: the Worker, the static site and the custom domain
4. Check the live site: pages, feed, and audio (full and ranged requests)
Needs `npx wrangler login` once.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import urllib.request
from pathlib import Path

SITE_DIR = Path(__file__).resolve().parent
BUCKET = "salt-spring-afternoon"
ORIGIN = "https://saltspring.chadpayne.ca"


def wrangler(*args: str, check: bool = True) -> subprocess.CompletedProcess:
    env = dict(os.environ, WRANGLER_SEND_METRICS="false")
    cmd = f'source "$HOME/.nvm/nvm.sh" >/dev/null 2>&1; npx --yes wrangler@4 {" ".join(_quote(a) for a in args)}'
    result = subprocess.run(["bash", "-c", cmd], cwd=SITE_DIR, capture_output=True, text=True, env=env)
    if check and result.returncode != 0:
        raise SystemExit(f"wrangler {' '.join(args)} failed:\n{result.stdout[-2000:]}\n{result.stderr[-2000:]}")
    return result


def _quote(arg: str) -> str:
    return "'" + arg.replace("'", "'\\''") + "'"


def request(url: str, method: str = "GET", headers: dict | None = None) -> tuple[int, dict, bytes]:
    req = urllib.request.Request(url, method=method, headers={"User-Agent": "salt-spring-deploy-check", **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, dict(r.headers), r.read(2048)
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), b""


def check() -> bool:
    catalog = json.loads((SITE_DIR / "public" / "catalog.json").read_text())
    ok = True
    for path in ("/", "/credits.html", "/catalog.json", "/feed.xml", "/cover.jpg", "/chapters/01.json"):
        status, _, _ = request(ORIGIN + path)
        print(f"  {status}  {path}")
        ok &= status == 200
    for ep in catalog["episodes"]:
        url = ORIGIN + ep["audio"]
        status, headers, _ = request(url, "HEAD")
        length = int(headers.get("Content-Length", headers.get("content-length", 0)))
        r_status, r_headers, body = request(url, headers={"Range": "bytes=1000-1999"})
        good = status == 200 and length == ep["bytes"] and r_status == 206 and len(body) == 1000
        print(f"  {'ok ' if good else 'BAD'}  day {ep['number']}: HEAD {status} ({length} bytes), range {r_status} "
              f"{r_headers.get('Content-Range', r_headers.get('content-range', ''))}")
        ok &= good
    return ok


def main() -> None:
    if "--check-only" in sys.argv:
        sys.exit(0 if check() else 1)
    subprocess.run([sys.executable, str(SITE_DIR / "generate.py")], check=True)
    uploads = json.loads((SITE_DIR / "uploads.json").read_text())

    listing = wrangler("r2", "bucket", "list", check=False)
    if "Please enable R2" in listing.stdout + listing.stderr:
        raise SystemExit("R2 is not enabled yet: Cloudflare dashboard → Storage & Databases → R2.")
    if f"name:           {BUCKET}" not in listing.stdout and BUCKET not in listing.stdout:
        wrangler("r2", "bucket", "create", BUCKET)
        print(f"created bucket {BUCKET}")

    record = SITE_DIR / ".uploaded.json"
    done = set(json.loads(record.read_text())) if record.exists() else set()
    for key, path in uploads.items():
        if key in done:
            continue
        print(f"uploading {key} ({Path(path).stat().st_size / 1e6:.0f} MB)…", flush=True)
        wrangler("r2", "object", "put", f"{BUCKET}/{key}", "--file", path, "--content-type", "audio/mpeg",
                 "--cache-control", "public, max-age=31536000, immutable", "--remote")
        done.add(key)
        record.write_text(json.dumps(sorted(done), indent=1) + "\n")

    out = wrangler("deploy")
    print("\n".join(line for line in out.stdout.splitlines() if line.strip() and "wrangler" not in line)[-1500:])
    print("checking the live site:")
    sys.exit(0 if check() else 1)


if __name__ == "__main__":
    main()
