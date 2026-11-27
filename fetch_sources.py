#!/usr/bin/env python3
"""Download the recordings for days 2-6 and record where each came from.

Writes sources/<local>.mp3 and adds entries to sources/manifest.json:
{local: {item, file, url, license}}. Safe to re-run: existing files are skipped.
"""
from __future__ import annotations

import json
import re
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SRC = Path(__file__).resolve().parent / "sources"
COLLECTION = "MusopenCollectionAsFlac"
CHOPIN = "musopen-chopin"
LICENSES = {COLLECTION: "Public Domain Mark 1.0 (Musopen)", CHOPIN: "CC0 1.0 (Musopen)", "suite-no.-2": "Public domain in Canada only (1958 recording)"}

# local name -> (archive item, folder or None, track selector)
# Selectors: an index into the folder's sorted mp3 list, or an exact filename.
WANT: dict[str, tuple[str, str | None, int | str]] = {
    # Day 2: Grand Tours
    "e2-borodin-steppes.mp3": (COLLECTION, "Borodin_InTheSteppesOfCentralAsia", 0),
    **{f"e2-mendelssohn-scottish-{i + 1}.mp3": (COLLECTION, "Mendelssohn_ScottishSymphony", i) for i in range(4)},
    "e2-chopin-nocturne-op15-1.mp3": (CHOPIN, None, "Nocturne Op. 15 no. 1 In F major.mp3"),
    "e2-grieg-anitra.mp3": (COLLECTION, "Greig_PeerGynt", 2),
    **{f"e2-mendelssohn-italian-{i + 1}.mp3": (COLLECTION, "Mendelssohn_ItalianSymphony", i) for i in range(4)},
    "e2-dvorak-american-finale.mp3": (COLLECTION, "Dvorak_StringQuartetNo.12inFMajorOp.96", 3),
    "e2-chopin-ballade-1.mp3": (CHOPIN, None, "Ballade no. 1 - Op. 23.mp3"),
    "e2-chopin-waltz-op34-2.mp3": (CHOPIN, None, "WaltzOp.34No.2InAMinor.mp3"),
    # Day 3: Heroes
    "e3-beethoven-egmont.mp3": (COLLECTION, "Beethoven_EgmontOvertureOp.84", 0),
    **{f"e3-beethoven-eroica-{i + 1}.mp3": (COLLECTION, "Beethoven_SymphonyNo.3Eroica", i) for i in range(4)},
    "e3-bach-goldberg-var13.mp3": (COLLECTION, "Bach_GoldbergVariations", "Variation13"),
    "e3-mozart-magic-flute.mp3": (COLLECTION, "Mozart_MagicFluteOverture", 0),
    "e3-grieg-mountain-king.mp3": (COLLECTION, "Greig_PeerGynt", 3),
    "e3-beethoven-coriolan.mp3": (COLLECTION, "Beethoven_CoriolanOverture", 0),
    "e3-chopin-polonaise-op53.mp3": (CHOPIN, None, "PolonaiseOp.53InAFlatMajorheroic.mp3"),
    "e3-brahms-tragic.mp3": (COLLECTION, "Brahms_TragicOverture", 0),
    "e3-chopin-nocturne-op27-2.mp3": (CHOPIN, None, "NocturneOp27No2.mp3"),
    # Day 4: Autumn Light
    "e4-mendelssohn-op80-adagio.mp3": (COLLECTION, "Mendelssohn_StringQuartetNo.6inFMinorOp.80", 2),
    **{f"e4-brahms-4-{i + 1}.mp3": (COLLECTION, "Brahms_SymphonyNo.4inEMinor", i) for i in range(4)},
    "e4-bach-goldberg-var25.mp3": (COLLECTION, "Bach_GoldbergVariations", "Variation25"),
    "e4-schubert-d959-andantino.mp3": (COLLECTION, "Schubert_SonataInAMinorD.959", 1),
    "e4-mozart-k421-andante.mp3": (COLLECTION, "Mozart_StringQuartetNo.15inDMinorK421", 1),
    "e4-haydn-lark-adagio.mp3": (COLLECTION, "Haydn_StringQuartetInDMajorOp.64", 1),
    "e4-grieg-aase.mp3": (COLLECTION, "Greig_PeerGynt", 1),
    "e4-chopin-ballade-4.mp3": (CHOPIN, None, "Ballade no. 4 - Op. 52.mp3"),
    "e4-chopin-nocturne-op62-2.mp3": (CHOPIN, None, "Nocturne Op. 62 no. 2 in E major.mp3"),
    # Day 5: Slavic Winter
    "e5-rimsky-russian-easter.mp3": (COLLECTION, "Rimsky-Korsakov_RussianOverture", 0),
    **{f"e5-tchaikovsky-6-{i + 1}.mp3": (COLLECTION, "Tchaikovsky_SymphonyPathetique", i) for i in range(4)},
    "e5-borodin-q2-allegro.mp3": (COLLECTION, "Borodin_StringQuartetNo.2inDMajor", 0),
    "e5-chopin-mazurka-op17-4.mp3": (CHOPIN, None, "Mazurka Op. 17 no. 4 in A minor.mp3"),
    "e5-dvorak-op51-dumka.mp3": (COLLECTION, "Dvorak_StringQuartetNo.10inEFlatOp.51", 1),
    "e5-borodin-q1-andante.mp3": (COLLECTION, "Borodin_StringQuartetNo.1inAMajor", 1),
    "e5-dvorak-op51-finale.mp3": (COLLECTION, "Dvorak_StringQuartetNo.10inEFlatOp.51", 3),
    "e5-chopin-waltz-op69-2.mp3": (CHOPIN, None, "Waltz Op. 69 no. 2 in B minor.mp3"),
    # Day 6: Friends and Letters
    "e6-mozart-k465-i.mp3": (COLLECTION, "Mozart_StringQuartetNo.19inCMajorK465", 0),
    **{f"e6-brahms-3-{i + 1}.mp3": (COLLECTION, "Brahms_SymphonyNo.3inFMajor", i) for i in range(4)},
    "e6-schubert-d664-andante.mp3": (COLLECTION, "Schubert_SonataInAMajorD.664", 1),
    "e6-mozart-figaro.mp3": (COLLECTION, "Mozart_MarriageOfFigaro", 0),
    "e6-haydn-lark-menuetto.mp3": (COLLECTION, "Haydn_StringQuartetInDMajorOp.64", 2),
    "e6-haydn-lark-finale.mp3": (COLLECTION, "Haydn_StringQuartetInDMajorOp.64", 3),
    **{f"e6-mozart-40-{i + 1}.mp3": (COLLECTION, "Mozart_SymphonyNo.40inGMinor", i) for i in range(4)},
    "e6-chopin-nocturne-op9-2.mp3": (CHOPIN, None, "Nocturne Op. 9 no. 2 in E flat major.mp3"),
    "e6-chopin-waltz-op64-1.mp3": (CHOPIN, None, "Waltz Op. 64 no. 1 in D flat major.mp3"),
    "e6-chopin-waltz-op64-2.mp3": (CHOPIN, None, "Waltz Op. 64 no. 2 in C sharp minor.mp3"),
    "e6-chopin-nocturne-op32-1.mp3": (CHOPIN, None, "Nocturne Op. 32 no. 1 in B major.mp3"),
}

# Day 1 files, for the manifest (already downloaded).
DAY1 = {
    "00-respighi-suite2-dorati.mp3": ("suite-no.-2", "Suite No. 2.mp3"),
    "01-mendelssohn-hebrides.mp3": (COLLECTION, "Mendelssohn_Hebrides/FelixMendelssohn-HebridesOvertureFingalsCave.mp3"),
    "02-dvorak-american-lento.mp3": (COLLECTION, "Dvorak_StringQuartetNo.12inFMajorOp.96/AntonnDvorak-StringQuartetNo.12InFMajorOp.96American-02-Lento.mp3"),
    "03a-brahms2-i.mp3": (COLLECTION, "Brahms_SymphonyNo.2inDMajor/JohannesBrahms-SymphonyNo.2InDMajorOp.73-01-AllegroNonTroppo.mp3"),
    "03b-brahms2-ii.mp3": (COLLECTION, "Brahms_SymphonyNo.2inDMajor/JohannesBrahms-SymphonyNo.2InDMajorOp.73-02-AdagioNonToppo.mp3"),
    "03c-brahms2-iii.mp3": (COLLECTION, "Brahms_SymphonyNo.2inDMajor/JohannesBrahms-SymphonyNo.2InDMajorOp.73-03-AllegrettoGraziosotake1.mp3"),
    "03d-brahms2-iv.mp3": (COLLECTION, "Brahms_SymphonyNo.2inDMajor/JohannesBrahms-SymphonyNo.2InDMajorOp.73-04-AllegroConSpirito.mp3"),
    "04-bach-goldberg-aria.mp3": (COLLECTION, "Bach_GoldbergVariations/JohannSebastianBach-01-GoldbergVariationsBwv.988-Aria.mp3"),
    "05-grieg-morning.mp3": (COLLECTION, "Greig_PeerGynt/EdvardGrieg-PeerGyntSuiteNo.1Op.46-01-Morning.mp3"),
    "06-schubert-d664-i.mp3": (COLLECTION, "Schubert_SonataInAMajorD.664/FranzSchubert-SonataInAMajorD.664-01-AllegroModerato.mp3"),
    "07-borodin-q2-notturno.mp3": (COLLECTION, "Borodin_StringQuartetNo.2inDMajor/AlexanderBorodin-StringQuartetNo.2InDMajor-03-NocturneAndante.mp3"),
    "08-haydn-lark-i.mp3": (COLLECTION, "Haydn_StringQuartetInDMajorOp.64/JosephHaydn-StringQuartetInDOp.645H363Lark-01-AllegroModerato.mp3"),
    "09-smetana-vltava.mp3": (COLLECTION, "Smetana_Vltava/BedichSmetana-MVlast-Vltava.mp3"),
    "10-suk-meditation.mp3": (COLLECTION, "Suk_Meditation/JosefSuk-Meditation.mp3"),
}


def url(item: str, name: str) -> str:
    return f"https://archive.org/download/{item}/{urllib.parse.quote(name)}"


def main() -> None:
    SRC.mkdir(exist_ok=True)
    listings: dict[str, list[str]] = {}
    for item in (COLLECTION, CHOPIN):
        meta = json.load(urllib.request.urlopen(f"https://archive.org/metadata/{item}", timeout=120))
        listings[item] = sorted(f["name"] for f in meta["files"] if f["name"].lower().endswith(".mp3"))

    resolved: dict[str, tuple[str, str]] = {}
    for local, (item, folder, sel) in WANT.items():
        names = [n for n in listings[item] if folder is None or n.startswith(folder + "/")]
        if isinstance(sel, int):
            name = names[sel]
        else:
            matches = [n for n in names if n.endswith("/" + sel) or n == sel or re.search(rf"-{re.escape(sel)}\.mp3$", n)]
            if len(matches) != 1:
                raise SystemExit(f"{local}: expected one match for {sel!r}, got {matches[:4]}")
            name = matches[0]
        resolved[local] = (item, name)

    def fetch(local: str) -> str:
        out = SRC / local
        if out.exists() and out.stat().st_size > 0:
            return f"have {local}"
        item, name = resolved[local]
        tmp = out.with_suffix(".part")
        with urllib.request.urlopen(url(item, name), timeout=300) as r, open(tmp, "wb") as f:
            while chunk := r.read(1 << 20):
                f.write(chunk)
        tmp.rename(out)
        return f"got  {local} ({out.stat().st_size / 1e6:.0f} MB)"

    with ThreadPoolExecutor(8) as pool:
        for line in pool.map(fetch, resolved):
            print(line, flush=True)

    manifest = {local: {"item": item, "file": name, "url": url(item, name), "license": LICENSES[item]}
                for local, (item, name) in {**DAY1, **resolved}.items()}
    (SRC / "manifest.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False) + "\n")
    print(f"manifest: {len(manifest)} files")


if __name__ == "__main__":
    main()
