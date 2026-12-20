"""Generate the AI background for each carousel slide (PAID) with ANY image model.

Per slide: the chosen image model (Gemini / Nano Banana, OpenAI GPT Image, Replicate, fal.ai,
kie.ai or any OpenAI-compatible API) gets the slide's image_prompt plus the carousel's style
reference (+ the real logo and an optional subject image) and returns a styled background.
Pick the provider with IMAGE_PROVIDER / IMAGE_MODEL and that provider's key in .env
(see .env.example and image_providers.py).

Idempotent: slides that already have a downloaded bg_file are skipped, so a
partially failed run can simply be re-run.

Usage: python carousel_generate.py <run_dir>
"""
from __future__ import annotations

import json
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import carousel_config as cfg
import image_providers


def _local(path) -> Path:
    p = Path(path)
    return p if p.is_absolute() else cfg.CAROUSEL_ROOT / p


def _style_ref(plan: dict) -> Path:
    """The ONE style sheet for this carousel: plan.style_reference, else the sheet of the
    plan's theme (assets/styles/<theme>.jpg), else the legacy bundled reference."""
    cands = []
    if plan.get("style_reference"):
        cands.append(_local(plan["style_reference"]))
    if plan.get("theme"):
        cands.append(cfg.ASSETS_DIR / "styles" / f"{plan['theme']}.jpg")
    cands.append(cfg.STYLE_REFERENCE)
    for c in cands:
        if c.exists():
            print(f"style reference: {c.relative_to(cfg.CAROUSEL_ROOT)}")
            return c
    raise SystemExit(f"No style reference found (tried {', '.join(str(c) for c in cands)}).")


def _logo(plan: dict, slide: dict):
    """The real logo of the company the carousel is about (knowledge/logos.md) — passed as
    an extra reference image so the model sees the actual mark instead of inventing one."""
    lg = slide.get("logo", plan.get("logo"))
    if not lg or slide.get("logo_in_prompt") is False:
        return None
    p = _local(lg)
    if p.suffix.lower() == ".svg":
        png = p.with_suffix(".png")
        if not png.exists():
            print(f"[slide {slide['index']}] logo {p.name} is SVG and has no .png twin; skipping it")
            return None
        p = png
    return p if p.exists() else None


def _subject(slide: dict):
    """Optional extra input image (the 'content' image) for this slide."""
    s = slide.get("subject_image")
    if not s:
        return None
    if str(s).startswith("http"):          # a web image: fetch it once, then send it like a local file
        import requests
        p = cfg.RUNS_DIR / ".subject-cache" / f"slide{slide['index']:02d}{Path(str(s).split('?')[0]).suffix or '.png'}"
        if not p.exists():
            p.parent.mkdir(parents=True, exist_ok=True)
            r = requests.get(s, timeout=120)
            r.raise_for_status()
            p.write_bytes(r.content)
        return p
    p = _local(s)
    if not p.exists():
        raise SystemExit(f"[slide {slide['index']}] subject_image not found: {p}")
    return p


def _process(slide: dict, style: Path, media_dir: Path, plan: dict, provider, model: str) -> dict:
    idx = slide["index"]
    bg = media_dir / f"slide{idx:02d}.png"

    if slide.get("bg_file") and bg.exists():
        print(f"[slide {idx}] bg exists, skipping")
        return slide

    refs = [style]
    lg = _logo(plan, slide)
    if lg:
        refs.append(lg)
    su = _subject(slide)
    if su:
        refs.append(su)

    print(f"[slide {idx}] generating background ({provider.name} · {model or 'default model'})"
          f"{' + logo' if lg else ''}{' + subject' if su else ''}")
    provider.generate(slide["image_prompt"], refs, bg, model)
    slide["bg_file"] = str(bg)
    print(f"[slide {idx}] bg -> {bg}")
    return slide


def generate(run_dir):
    run_dir = Path(run_dir)
    plan_path = run_dir / "plan.json"
    plan = json.loads(plan_path.read_text())
    media_dir = run_dir / "media"
    media_dir.mkdir(parents=True, exist_ok=True)

    provider, model = image_providers.resolve()
    print(f"image provider: {provider.name} · model: {model or '(API default)'}")
    style = _style_ref(plan)

    slides = plan["slides"]
    errors = []
    with ThreadPoolExecutor(max_workers=cfg.WORKERS) as ex:
        futs = {ex.submit(_process, s, style, media_dir, plan, provider, model): s["index"] for s in slides}
        for fut in as_completed(futs):
            i = futs[fut]
            try:
                fut.result()
            except Exception as e:  # noqa: BLE001 - collect + report all slide errors
                print(f"[slide {i}] ERROR: {e}")
                errors.append((i, str(e)))
            plan_path.write_text(json.dumps(plan, indent=2))  # persist after each

    plan_path.write_text(json.dumps(plan, indent=2))
    if errors:
        print(f"\n{len(errors)} slide(s) failed: {[e[0] for e in errors]}. "
              f"Re-run this command to retry only the failed slides.")
        raise SystemExit(1)
    print(f"\nAll {len(slides)} backgrounds generated -> {media_dir}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("usage: python carousel_generate.py <run_dir>")
        raise SystemExit(1)
    generate(sys.argv[1])
