"""Open finished carousels in the browser, with one-click download of every slide as a zip.

    python carousel/scripts/preview.py                 # newest carousel in carousel/output/
    python carousel/scripts/preview.py <folder> ...    # any folder(s) of slides (e.g. a seamless project's out/)
    python carousel/scripts/preview.py --all           # every carousel in carousel/output/
    ... [--port 8765] [--no-open]

Serves on http://localhost:<port>/ until you stop it (Ctrl+C). Nothing leaves this computer.
"""
import html
import io
import socket
import sys
import urllib.parse
import webbrowser
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent          # carousel/
OUTPUT = ROOT / "output"
EXTS = {".png", ".jpg", ".jpeg", ".webp", ".mp4"}


def slides(folder: Path):
    """Numbered slides (01.png, 02.jpg ...) first; any other picture/video after."""
    files = [f for f in folder.iterdir() if f.is_file() and f.suffix.lower() in EXTS]
    nums = [f for f in files if f.stem.isdigit()]
    # a seamless project has 01.jpg (post these) and 01.png (2x masters): show the jpg once
    by_stem = {}
    for f in sorted(nums, key=lambda f: (f.stem, f.suffix.lower() != ".jpg")):
        by_stem.setdefault(f.stem, f)
    rest = sorted(f for f in files if not f.stem.isdigit())
    out = [by_stem[k] for k in sorted(by_stem, key=int)] + rest
    sub = folder / "motion"
    if sub.is_dir():
        out += sorted(f for f in sub.iterdir() if f.suffix.lower() == ".mp4")
    return out


def pick_folders(args):
    if "--all" in args:
        return sorted((d for d in OUTPUT.iterdir() if d.is_dir() and slides(d)), key=lambda d: d.name, reverse=True)
    paths = [Path(a).resolve() for a in args if not a.startswith("--") and not a.isdigit()]
    if paths:
        for p in paths:
            if not p.is_dir():
                sys.exit(f"not a folder: {p}")
        return paths
    done = [d for d in OUTPUT.iterdir() if d.is_dir() and slides(d)] if OUTPUT.is_dir() else []
    if not done:
        sys.exit(f"no carousels in {OUTPUT} yet")
    return [max(done, key=lambda d: d.stat().st_mtime)]


def page(folders):
    e = html.escape
    sections = []
    for i, d in enumerate(folders):
        items = []
        for f in slides(d):
            url = f"/f/{i}/{urllib.parse.quote(f.relative_to(d).as_posix())}"
            media = (f'<video src="{url}" controls loop muted playsinline></video>' if f.suffix.lower() == ".mp4"
                     else f'<img src="{url}" loading="lazy" alt="{e(f.name)}">')
            items.append(f'<figure>{media}<figcaption><span>{e(f.name)}</span>'
                         f'<a href="{url}" download="{e(f.name)}">download</a></figcaption></figure>')
        sections.append(f"""
<section>
  <header><div><h2>{e(d.name)}</h2><p>{len(items)} file(s) · {e(str(d))}</p></div>
  <a class="btn" href="/zip/{i}">Download all (.zip)</a></header>
  <div class="strip">{''.join(items)}</div>
</section>""")
    many = (f'<a class="btn ghost" href="/zip/all">Download every carousel (.zip)</a>' if len(folders) > 1 else "")
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Carousel preview</title>
<style>
 :root{{--bg:#141412;--fg:#f1efe9;--mut:#a39f96;--card:#1e1d1a;--line:#2f2d29}}
 *{{box-sizing:border-box}} body{{margin:0;background:var(--bg);color:var(--fg);font:15px/1.5 system-ui,sans-serif}}
 main{{padding:28px 24px 60px}} h1{{margin:0 0 4px;font-size:26px}} .top{{display:flex;justify-content:space-between;align-items:center;gap:16px;margin-bottom:20px}}
 section{{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px;margin-bottom:24px}}
 section header{{display:flex;justify-content:space-between;align-items:center;gap:16px;margin-bottom:14px}}
 h2{{margin:0;font-size:18px}} p{{margin:0;color:var(--mut);font-size:13px;word-break:break-all}}
 .strip{{display:flex;gap:14px;overflow-x:auto;scroll-snap-type:x mandatory;padding-bottom:10px}}
 figure{{margin:0;flex:0 0 auto;width:min(360px,80vw);scroll-snap-align:start}}
 img,video{{display:block;width:100%;aspect-ratio:4/5;object-fit:contain;background:#000;border-radius:8px}}
 figcaption{{display:flex;justify-content:space-between;font-size:13px;color:var(--mut);margin-top:6px}}
 a{{color:var(--fg)}} .btn{{background:var(--fg);color:var(--bg);text-decoration:none;font-weight:700;padding:10px 16px;border-radius:999px;white-space:nowrap}}
 .ghost{{background:none;color:var(--fg);border:1px solid var(--fg)}}
</style></head><body><main>
<div class="top"><div><h1>Your carousel</h1><p>Swipe sideways to check every slide, then download.</p></div>{many}</div>
{''.join(sections)}
</main></body></html>"""


def make_handler(folders):
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def send(self, code, body, ctype, extra=None):
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            for k, v in (extra or {}).items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(body)

        def zipped(self, dirs):
            buf = io.BytesIO()
            with zipfile.ZipFile(buf, "w", zipfile.ZIP_STORED) as z:
                for d in dirs:
                    for f in slides(d):
                        arc = f.relative_to(d).as_posix()
                        z.write(f, f"{d.name}/{arc}" if len(dirs) > 1 else arc)
            name = dirs[0].name if len(dirs) == 1 else "carousels"
            return buf.getvalue(), name

        def do_GET(self):
            path = urllib.parse.unquote(urllib.parse.urlparse(self.path).path)
            parts = path.strip("/").split("/", 2)
            if path == "/":
                return self.send(200, page(folders).encode(), "text/html; charset=utf-8")
            if parts[0] == "zip" and len(parts) == 2:
                dirs = folders if parts[1] == "all" else (
                    [folders[int(parts[1])]] if parts[1].isdigit() and int(parts[1]) < len(folders) else None)
                if dirs:
                    body, name = self.zipped(dirs)
                    return self.send(200, body, "application/zip",
                                     {"Content-Disposition": f'attachment; filename="{name}.zip"'})
            if parts[0] == "f" and len(parts) == 3 and parts[1].isdigit() and int(parts[1]) < len(folders):
                base = folders[int(parts[1])].resolve()
                f = (base / parts[2]).resolve()
                if f.is_file() and base in f.parents and f.suffix.lower() in EXTS:   # nothing outside the folder
                    ctype = {".png": "image/png", ".webp": "image/webp", ".mp4": "video/mp4"}.get(
                        f.suffix.lower(), "image/jpeg")
                    return self.send(200, f.read_bytes(), ctype, {"Cache-Control": "no-store"})
            self.send(404, b"not found", "text/plain")
    return H


def free_port(want):
    for p in [want, *range(want + 1, want + 30)]:
        with socket.socket() as s:
            if s.connect_ex(("127.0.0.1", p)):
                return p
    sys.exit("no free port near %d" % want)


def main():
    args = sys.argv[1:]
    folders = pick_folders(args)
    port = free_port(int(args[args.index("--port") + 1]) if "--port" in args else 8765)
    srv = ThreadingHTTPServer(("127.0.0.1", port), make_handler(folders))
    url = f"http://localhost:{port}/"
    print(f"Preview: {url}  ({len(folders)} carousel(s)). Stop with Ctrl+C.", flush=True)
    if "--no-open" not in args:
        webbrowser.open(url)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
