"""Index of paper cutouts, so pictures are looked at once and then found by text.

Files live in carousel/assets/papercut/library/: img/ (originals), cut/ (transparent PNGs made
on demand), catalog.json (the index) and INDEX.md (the same index, readable).

    python cutout_library.py add <list.txt>       lines of: <category> <pin_id> <i.pinimg path>
    python cutout_library.py label <labels.json>  {"id": {"desc": "...", "tags": "...", "note": "..."}}
    python cutout_library.py find <word> [...]    text search; opens no images
    python cutout_library.py cut <id> [...]       remove a plain or checkerboard background
"""
import hashlib
import json
import os
import sys
import urllib.request
from datetime import date
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

# CAROUSEL_LIB=scrapbook works on another style's library
LIB = Path(__file__).resolve().parent.parent / "assets" / os.environ.get("CAROUSEL_LIB", "papercut") / "library"
CATALOG = LIB / "catalog.json"


def load():
    return json.loads(CATALOG.read_text(encoding="utf-8")) if CATALOG.exists() else {}


def save(cat):
    CATALOG.write_text(json.dumps(cat, indent=1, ensure_ascii=False), encoding="utf-8")
    rows = ["# Cutout library", "", "| id | category | description | note | pin |", "|---|---|---|---|---|"]
    rows += [f"| {k} | {v['category']} | {v.get('desc', '')} | {v.get('note', '')} | {v['pin']} |"
             for k, v in cat.items()]
    (LIB / "INDEX.md").write_text("\n".join(rows) + "\n", encoding="utf-8")


def add(listing):
    cat = load()
    (LIB / "img").mkdir(parents=True, exist_ok=True)
    known_pins = {v["pin"] for v in cat.values()}
    known_hashes = {v["sha1"] for v in cat.values()}
    for line in Path(listing).read_text(encoding="utf-8").split("\n"):
        if not line.strip():
            continue
        category, pin_id, path = line.split()
        pin = f"https://in.pinterest.com/pin/{pin_id}/"
        if pin in known_pins:
            continue
        req = urllib.request.Request(f"https://i.pinimg.com/736x/{path}", headers={"User-Agent": "Mozilla/5.0"})
        try:
            data = urllib.request.urlopen(req, timeout=45).read()
        except Exception as e:  # noqa: BLE001
            print(f"failed {pin_id}: {e}")
            continue
        digest = hashlib.sha1(data).hexdigest()
        if digest in known_hashes or not data.startswith(b"\xff\xd8"):
            print(f"skipped {pin_id}: duplicate or not a JPEG")
            continue
        n = 1 + sum(v["category"] == category for v in cat.values())
        key = f"{category}-{n:02d}"
        (LIB / "img" / f"{key}.jpg").write_bytes(data)
        w, h = Image.open(LIB / "img" / f"{key}.jpg").size
        cat[key] = {"category": category, "file": f"img/{key}.jpg", "pin": pin, "size": [w, h],
                    "sha1": digest, "added": date.today().isoformat(), "rights": "unknown (Pinterest)"}
        known_pins.add(pin)
        known_hashes.add(digest)
        save(cat)
    print(f"{len(cat)} item(s) in {LIB}")


def label(path):
    cat = load()
    for key, fields in json.loads(Path(path).read_text(encoding="utf-8")).items():
        cat[key].update(fields)
    save(cat)


def find(words):
    for key, v in load().items():
        text = " ".join([key, v["category"], v.get("desc", ""), v.get("tags", ""), v.get("note", "")]).lower()
        if all(w.lower() in text for w in words):
            print(f"{key:12s} {v.get('desc', '')}  [{v.get('note', '')}]")


def cut(keys, tol=26):
    import numpy as np
    cat = load()
    (LIB / "cut").mkdir(exist_ok=True)
    for key in keys:
        rgb = Image.open(LIB / cat[key]["file"]).convert("RGB")
        a = np.asarray(rgb).astype(int)
        border = np.concatenate([a[:3].reshape(-1, 3), a[-3:].reshape(-1, 3),
                                 a[:, :3].reshape(-1, 3), a[:, -3:].reshape(-1, 3)])
        # the one or two commonest edge colours (two = a drawn checkerboard)
        cols, counts = np.unique(border // 12, axis=0, return_counts=True)
        like_bg = np.zeros(a.shape[:2], bool)
        for i in np.argsort(counts)[::-1][:4]:
            if counts[i] > 0.08 * len(border):
                like_bg |= np.abs(a - (cols[i] * 12 + 6)).max(axis=2) <= tol
        # only background touching the edge is removed
        mask = Image.fromarray(np.where(like_bg, 255, 0).astype("uint8"))
        framed = Image.new("L", (rgb.width + 2, rgb.height + 2), 255)
        framed.paste(mask, (1, 1))
        ImageDraw.floodfill(framed, (0, 0), 128)
        outside = np.asarray(framed)[1:-1, 1:-1] == 128
        alpha = Image.fromarray(np.where(outside, 0, 255).astype("uint8")).filter(ImageFilter.MedianFilter(5))
        rgb.putalpha(alpha)
        out = LIB / "cut" / f"{key}.png"
        rgb.crop(rgb.getbbox()).save(out)
        cat[key]["cut"] = f"cut/{key}.png"
        print(out)
    save(cat)


if __name__ == "__main__":
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd == "add":
        add(args[0])
    elif cmd == "label":
        label(args[0])
    elif cmd == "find":
        find(args)
    elif cmd == "cut":
        cut(args)
    else:
        print(__doc__)
