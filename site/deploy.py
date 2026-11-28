#!/usr/bin/env python3
"""Publish the public edition to saltspring.chadpayne.ca.

    python3 site/deploy.py [--r2] [--prune] [--check-only]

1. site/generate.py: catalog.json, feed.xml, chapters/ (from program/public/catalog.json)
2. Upload any afternoon not yet published (file names carry a content hash):
   by default to the GitHub release "audio" of illmatix/salt-spring-afternoon (needs `gh auth login`);
   with --r2, to the R2 bucket (needs R2 enabled, and the r2_buckets binding in wrangler.jsonc)
3. wrangler deploy: the Worker, the static site and the custom domain (needs `npx wrangler login`)
4. Check the live site: pages, feed, and audio (full and ranged requests)
5. With --prune, and only if the checks pass: delete release audio the site no longer uses
"""
from __future__ import annotations

import json
import os
import socket
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

SITE_DIR = Path(__file__).resolve().parent
ORIGIN = "https://saltspring.chadpayne.ca"
REPO, RELEASE = "illmatix/salt-spring-afternoon", "audio"
BUCKET = "salt-spring-afternoon"


def wrangler(*args: str, check: bool = True) -> subprocess.CompletedProcess:
    env = dict(os.environ, WRANGLER_SEND_METRICS="false")
    quoted = " ".join("'" + a.replace("'", "'\\''") + "'" for a in args)
    result = subprocess.run(["bash", "-c", f'source "$HOME/.nvm/nvm.sh" >/dev/null 2>&1; npx --yes wrangler@4 {quoted}'],
                            cwd=SITE_DIR, capture_output=True, text=True, env=env)
    if check and result.returncode != 0:
        raise SystemExit(f"wrangler {' '.join(args)} failed:\n{result.stdout[-2000:]}\n{result.stderr[-2000:]}")
    return result


def publish_to_github(uploads: dict[str, str]) -> None:
    view = subprocess.run(["gh", "release", "view", RELEASE, "--repo", REPO, "--json", "assets", "-q", ".assets[].name"],
                          capture_output=True, text=True)
    if view.returncode != 0:
        raise SystemExit(f"GitHub release '{RELEASE}' not found on {REPO}; create it first:\n  gh release create {RELEASE} "
                         f"--repo {REPO} --title 'The afternoons: public edition audio' --notes '…'")
    missing = {k: p for k, p in uploads.items() if k not in set(view.stdout.split())}
    if not missing:
        print("audio: all afternoons already on the GitHub release")
        return
    with tempfile.TemporaryDirectory() as tmp:  # asset names come from file names, so link each file under its key
        links = []
        for key, path in missing.items():
            os.symlink(path, Path(tmp) / key)
            links.append(str(Path(tmp) / key))
            print(f"uploading {key} ({Path(path).stat().st_size / 1e6:.0f} MB)…", flush=True)
        subprocess.run(["gh", "release", "upload", RELEASE, "--repo", REPO, *links], check=True)


def prune_github(uploads: dict[str, str]) -> None:
    """Delete release assets the live site no longer uses (superseded builds). Only after a successful check."""
    view = subprocess.run(["gh", "release", "view", RELEASE, "--repo", REPO, "--json", "assets", "-q", ".assets[].name"],
                          capture_output=True, text=True, check=True)
    for name in view.stdout.split():
        if name.endswith(".mp3") and name not in uploads:
            subprocess.run(["gh", "release", "delete-asset", RELEASE, name, "--repo", REPO, "--yes"], check=True)
            print(f"pruned superseded {name}")


def publish_to_r2(uploads: dict[str, str]) -> None:
    listing = wrangler("r2", "bucket", "list", check=False)
    if "Please enable R2" in listing.stdout + listing.stderr:
        raise SystemExit("R2 is not enabled yet: Cloudflare dashboard → Storage & Databases → R2.")
    if BUCKET not in listing.stdout:
        wrangler("r2", "bucket", "create", BUCKET)
    record = SITE_DIR / ".uploaded.json"
    done = set(json.loads(record.read_text())) if record.exists() else set()
    for key, path in uploads.items():
        if key in done:
            continue
        print(f"uploading {key} to R2…", flush=True)
        wrangler("r2", "object", "put", f"{BUCKET}/{key}", "--file", path, "--content-type", "audio/mpeg",
                 "--cache-control", "public, max-age=31536000, immutable", "--remote")
        done.add(key)
        record.write_text(json.dumps(sorted(done), indent=1) + "\n")


def use_public_dns_if_needed(host: str) -> None:
    """Right after the first deploy, local resolvers may still cache "no such name" for a while.
    Then look the host up through Cloudflare's public resolver and use that address for the checks."""
    try:
        socket.getaddrinfo(host, 443)
        return
    except socket.gaierror:
        pass
    req = urllib.request.Request(f"https://cloudflare-dns.com/dns-query?name={host}&type=A", headers={"accept": "application/dns-json"})
    with urllib.request.urlopen(req, timeout=20) as r:
        address = next(a["data"] for a in json.load(r).get("Answer", []) if a["type"] == 1)
    print(f"  (local DNS doesn't know {host} yet; checking via {address})")
    real = socket.getaddrinfo
    socket.getaddrinfo = lambda h, *a, **k: real(address if h == host else h, *a, **k)


def request(url: str, method: str = "GET", headers: dict | None = None) -> tuple[int, dict, bytes]:
    req = urllib.request.Request(url, method=method, headers={"User-Agent": "salt-spring-deploy-check", **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, {k.lower(): v for k, v in r.headers.items()}, r.read(2048)
    except urllib.error.HTTPError as e:
        return e.code, {k.lower(): v for k, v in e.headers.items()}, b""


def check() -> bool:
    catalog = json.loads((SITE_DIR / "public" / "catalog.json").read_text())
    ok = True
    use_public_dns_if_needed(ORIGIN.removeprefix("https://"))
    for path in ("/", "/credits", "/catalog.json", "/feed.xml", "/cover.jpg", "/chapters/01.json"):
        status, _, _ = request(ORIGIN + path)
        print(f"  {status}  {path}")
        ok &= status == 200
    for ep in catalog["episodes"]:
        url = ORIGIN + ep["audio"]
        status, headers, _ = request(url, "HEAD")
        length = int(headers.get("content-length", 0))
        r_status, r_headers, body = request(url, headers={"Range": "bytes=1000-1999"})
        good = (status == 200 and length == ep["bytes"] and headers.get("content-type") == "audio/mpeg"
                and r_status == 206 and len(body) == 1000)
        print(f"  {'ok ' if good else 'BAD'}  day {ep['number']}: HEAD {status} ({length} bytes, {headers.get('content-type')}), "
              f"range {r_status} {r_headers.get('content-range', '')}")
        ok &= good
    return ok


def main() -> None:
    if "--check-only" in sys.argv:
        sys.exit(0 if check() else 1)
    subprocess.run([sys.executable, str(SITE_DIR / "generate.py")], check=True)
    uploads = json.loads((SITE_DIR / "uploads.json").read_text())
    publish_to_r2(uploads) if "--r2" in sys.argv else publish_to_github(uploads)
    out = wrangler("deploy")
    print("\n".join(line for line in out.stdout.splitlines() if line.strip())[-1500:])
    print("checking the live site:")
    ok = check()
    if ok and "--prune" in sys.argv and "--r2" not in sys.argv:
        prune_github(uploads)  # listeners mid-stream on an old file lose it, so prune outside broadcast hours
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
