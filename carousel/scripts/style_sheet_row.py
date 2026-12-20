"""Make a style's gallery pictures from a rendered test run, and add its row to style-references.jpg.

    python carousel/scripts/style_sheet_row.py <id> "<Name>" <run_dir> [--slides 1,2,3,4] [--no-reference]

Writes:
  carousel/assets/styles/<id>.jpg            4 slides side by side (the "sheet" the gallery shows)
  carousel/assets/styles/examples/<id>.jpg   slide 1 on its own
  carousel/style-references.jpg              a new numbered row "<N> <Name>" with the same 4 slides
                                             (N = the style's position in styles.json, else the next number;
                                             a row with the same name is replaced, never added twice)
"""
import json
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent          # carousel/
REF = ROOT / "style-references.jpg"
ROWS = ROOT / "assets" / "styles" / "reference-rows.json"   # where each row sits, so it can be replaced
W, M, G, LH = 2000, 20, 16, 68                          # same geometry as the existing rows


def font(size):
    for f in ("C:/Windows/Fonts/arialbd.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        if Path(f).exists():
            return ImageFont.truetype(f, size)
    return ImageFont.load_default(size)


def slide_files(run, picks):
    d = Path(run) / "slides"
    files = [d / f"slide{n:02d}.png" for n in picks]
    missing = [f for f in files if not f.exists()]
    if missing:
        sys.exit(f"missing slides: {', '.join(map(str, missing))} (render the run first)")
    return [Image.open(f).convert("RGB") for f in files]


def main():
    argv = sys.argv[1:]
    picks = [1, 2, 3, 4]
    if "--slides" in argv:
        i = argv.index("--slides")
        picks = [int(x) for x in argv[i + 1].split(",")]
        del argv[i:i + 2]
    a = [x for x in argv if not x.startswith("--")]
    if len(a) < 3:
        sys.exit(__doc__)
    sid, name, run = a[0], a[1], a[2]
    shots = slide_files(run, picks)

    styles = ROOT / "assets" / "styles"
    (styles / "examples").mkdir(parents=True, exist_ok=True)
    four = Image.new("RGB", (432 * len(shots) + 12 * (len(shots) - 1), 540), "white")
    for i, s in enumerate(shots):
        four.paste(s.resize((432, 540), Image.LANCZOS), (i * 444, 0))
    four.save(styles / f"{sid}.jpg", quality=88)
    shots[0].resize((864, 1080), Image.LANCZOS).save(styles / "examples" / f"{sid}.jpg", quality=90)
    print(f"gallery pictures: assets/styles/{sid}.jpg, assets/styles/examples/{sid}.jpg")
    if "--no-reference" in sys.argv:
        return

    ids = [s["id"] for s in json.loads((ROOT / "styles.json").read_text(encoding="utf-8"))["styles"]]
    sw = (W - 2 * M - 3 * G) // 4
    sh = sw * 5 // 4
    row = Image.new("RGB", (W, LH + sh + 10), "white")
    d = ImageDraw.Draw(row)
    rows = json.loads(ROWS.read_text(encoding="utf-8")) if ROWS.exists() else {}
    num = ids.index(sid) + 1 if sid in ids else len(ids) + 1
    d.text((M, 12), f"{num} {name}", font=font(44), fill="black")
    for i, s in enumerate(shots[:4]):
        row.paste(s.resize((sw, sh), Image.LANCZOS), (M + i * (sw + G), LH))

    old = Image.open(REF).convert("RGB") if REF.exists() else Image.new("RGB", (W, 0), "white")
    if sid in rows:                                     # replace this style's earlier row in place
        y0, y1 = rows[sid]
        top, bottom = old.crop((0, 0, W, y0)), old.crop((0, y1, W, old.height))
        new = Image.new("RGB", (W, top.height + row.height + bottom.height), "white")
        new.paste(top, (0, 0)); new.paste(row, (0, y0)); new.paste(bottom, (0, y0 + row.height))
        shift = row.height - (y1 - y0)
        rows = {k: ([v[0] + shift, v[1] + shift] if v[0] > y0 else v) for k, v in rows.items()}
        rows[sid] = [y0, y0 + row.height]
    else:
        new = Image.new("RGB", (W, old.height + row.height), "white")
        new.paste(old, (0, 0)); new.paste(row, (0, old.height))
        rows[sid] = [old.height, new.height]
    new.save(REF, quality=90)
    ROWS.write_text(json.dumps(rows, indent=1), encoding="utf-8")
    print(f"style-references.jpg: row {num} '{name}' ({new.width}x{new.height})")


if __name__ == "__main__":
    main()
