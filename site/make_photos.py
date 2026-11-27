#!/usr/bin/env python3
"""Fetch the site's photographs of south Salt Spring Island from Wikimedia Commons and make web sizes.

    python3 site/make_photos.py

Writes site/public/img/<name>-<width>.{webp,jpg} and site/public/img/credits.json. Each photo is
cropped (crop = left, top, right, bottom as fractions) and resized; the CC BY-SA 4.0 originals stay under
that licence in their adapted form, with credit on the page and in credits.json.
"""
from __future__ import annotations

import io
import json
import urllib.request
from pathlib import Path

from PIL import Image, ImageOps

OUT = Path(__file__).resolve().parent / "public" / "img"
UA = {"User-Agent": "salt-spring-afternoon (https://saltspring.chadpayne.ca)"}
KLAJBAN = {"author": "Michal Klajban", "license": "CC BY-SA 4.0", "license_url": "https://creativecommons.org/licenses/by-sa/4.0/"}

PHOTOS = {
    "valley": {
        "file": "View_from_Baynes_Peak,_Saltspring_Island,_British_Columbia,_Canada_04.jpg",
        "caption": "The farm valleys of south Salt Spring, seen from Baynes Peak", **KLAJBAN,
        "crop": (0.0, 0.30, 1.0, 0.86), "widths": (2400, 1200)},
    "ferry": {
        "file": "Skeena_Queen_approaches_Fulford.jpg",
        "caption": "The Skeena Queen gliding into Fulford Harbour on a February morning",
        "author": "Flata", "license": "CC0 1.0", "license_url": "https://creativecommons.org/publicdomain/zero/1.0/",
        "crop": (0.0, 0.12, 1.0, 0.87), "widths": (1200, 600)},
    "lane": {
        "file": "A_road_to_Ruckle_Heritage_Farm,_Saltspring_Island,_British_Columbia,_Canada_009.jpg",
        "caption": "The lane to the Ruckle Heritage Farm, at Beaver Point", **KLAJBAN,
        "crop": (0.14, 0.0, 0.86, 1.0), "widths": (1200, 600)},
    "house": {
        "file": "Ruckle_Heritage_Farm,_Saltspring_Island,_British_Columbia,_Canada_04.jpg",
        "caption": "The old farmhouse at the Ruckle Heritage Farm", **KLAJBAN,
        "crop": (0.0, 0.06, 1.0, 0.94), "widths": (1200, 600)},
    "barn": {
        "file": "Barn_of_Ruckle_Heritage_Farm,_Saltspring_Island,_British_Columbia,_Canada_07.jpg",
        "caption": "The Ruckle barn, built around 1920", **KLAJBAN,
        "crop": (0.10, 0.0, 0.90, 1.0), "widths": (1200, 600)},
}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    credits = {}
    for name, p in PHOTOS.items():
        url = f"https://commons.wikimedia.org/wiki/Special:FilePath/{p['file']}"
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
            im = ImageOps.exif_transpose(Image.open(io.BytesIO(r.read()))).convert("RGB")
        left, top, right, bottom = p["crop"]
        im = im.crop((round(left * im.width), round(top * im.height), round(right * im.width), round(bottom * im.height)))
        for width in p["widths"]:
            small = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
            small.save(OUT / f"{name}-{width}.webp", "WEBP", quality=74, method=6)
            small.save(OUT / f"{name}-{width}.jpg", "JPEG", quality=80, optimize=True, progressive=True)
        credits[name] = {k: p[k] for k in ("caption", "author", "license", "license_url")} | {
            "source": f"https://commons.wikimedia.org/wiki/File:{p['file']}", "size": [im.width, im.height],
            "changes": "cropped and resized"}
        print(f"{name:<7} {im.width}x{im.height} after crop -> {', '.join(str(w) for w in p['widths'])} px")
    (OUT / "credits.json").write_text(json.dumps(credits, indent=1, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
