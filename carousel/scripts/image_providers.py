"""Image providers for the PAID background path: bring ANY image model's API key.

Every provider takes the same request:
    generate(prompt, refs, dest)  ->  dest (a PNG on disk)
where `refs` are local reference images (the style sheet, a logo, a subject). They are
sent as bytes or base64 data URIs, so nothing has to be uploaded to a public host
(except for kie.ai, whose API only takes public URLs).

Providers (pick one with IMAGE_PROVIDER, or leave it on "auto"):

  gemini      Google Gemini / "Nano Banana"   GEMINI_API_KEY (or GOOGLE_API_KEY)
  openai      OpenAI GPT Image (ChatGPT)       OPENAI_API_KEY
  replicate   any image model on Replicate     REPLICATE_API_TOKEN
  fal         any image model on fal.ai        FAL_KEY
  kie         any image model on kie.ai        KIE_API_KEY
  openai-compatible   any server speaking the OpenAI Images API
                                               IMAGE_API_KEY + IMAGE_API_BASE_URL

"auto" uses the first provider in that list whose key is set. IMAGE_MODEL picks the model
on any provider (each has a sensible default). Provider APIs change: if a default model
is retired, set IMAGE_MODEL to a current one from the provider's docs.

    python carousel/scripts/image_providers.py            # which provider + model would run
"""
from __future__ import annotations

import base64
import json
import mimetypes
import os
import time
from pathlib import Path

import requests

import carousel_config as cfg

TIMEOUT = 300


# ---------------------------------------------------------------- helpers
def _key(*names: str) -> str:
    for n in names:
        v = os.getenv(n, "").strip()
        if v and not v.startswith("your_"):
            return v
    return ""


def _mime(p: Path) -> str:
    return mimetypes.guess_type(p.name)[0] or "image/png"


def _b64(p: Path) -> str:
    return base64.b64encode(Path(p).read_bytes()).decode()


def _data_uri(p: Path) -> str:
    return f"data:{_mime(p)};base64,{_b64(p)}"


def _save_b64(data: str, dest: Path) -> Path:
    dest.write_bytes(base64.b64decode(data))
    return _to_png(dest)


def _save_url(url: str, dest: Path) -> Path:
    if url.startswith("data:"):
        return _save_b64(url.split(",", 1)[1], dest)
    with requests.get(url, stream=True, timeout=TIMEOUT) as r:
        r.raise_for_status()
        with open(dest, "wb") as f:
            for chunk in r.iter_content(1 << 16):
                f.write(chunk)
    return _to_png(dest)


def _to_png(dest: Path) -> Path:
    """Providers may return JPEG/WebP; the pipeline expects a real PNG at dest."""
    try:
        from PIL import Image
        with Image.open(dest) as im:
            if im.format != "PNG":
                im.convert("RGB").save(dest, "PNG")
    except Exception:
        pass
    return dest


def _ratio() -> tuple[int, int]:
    w, h = (int(x) for x in cfg.BG_ASPECT.split(":"))
    return w, h


def _fail(name: str, r: requests.Response) -> RuntimeError:
    return RuntimeError(f"{name} error {r.status_code}: {r.text[:600]}")


# ---------------------------------------------------------------- providers
class Gemini:
    """Google Gemini image models ("Nano Banana"). generateContent REST API."""
    name, default_model = "gemini", "gemini-3-pro-image"
    key_names = ("GEMINI_API_KEY", "GOOGLE_API_KEY")
    base = "https://generativelanguage.googleapis.com/v1beta"

    def generate(self, prompt, refs, dest, model):
        parts = [{"text": prompt}] + [
            {"inline_data": {"mime_type": _mime(p), "data": _b64(p)}} for p in refs]
        img_cfg = {"aspectRatio": cfg.BG_ASPECT, "imageSize": cfg.BG_RESOLUTION}
        for attempt in range(3):
            body = {"contents": [{"role": "user", "parts": parts}],
                    "generationConfig": {"responseModalities": ["TEXT", "IMAGE"], "imageConfig": img_cfg}}
            r = requests.post(f"{self.base}/models/{model}:generateContent",
                              headers={"x-goog-api-key": _key(*self.key_names)}, json=body, timeout=TIMEOUT)
            if r.status_code == 400 and "imageSize" in img_cfg:      # older model: no size option
                img_cfg.pop("imageSize")
                continue
            if r.status_code == 400 and img_cfg.get("aspectRatio") == cfg.BG_ASPECT and cfg.BG_ASPECT != "3:4":
                img_cfg["aspectRatio"] = "3:4"                       # nearest common portrait ratio;
                continue                                             # templates crop to 4:5 (cover)
            if r.status_code != 200:
                raise _fail("Gemini", r)
            for cand in r.json().get("candidates", []):
                for part in cand.get("content", {}).get("parts", []):
                    inline = part.get("inlineData") or part.get("inline_data")
                    if inline and inline.get("data"):
                        return _save_b64(inline["data"], dest)
            raise RuntimeError(f"Gemini returned no image: {r.text[:600]}")
        raise _fail("Gemini", r)


class OpenAI:
    """OpenAI GPT Image (the image model behind ChatGPT). /v1/images/edits with reference images."""
    name, default_model = "openai", ""          # "" = let the API use its current default model
    key_names = ("OPENAI_API_KEY",)
    base_env, base_default = "OPENAI_BASE_URL", "https://api.openai.com/v1"

    def _size(self) -> str:
        w, h = _ratio()
        long_edge = {"1K": 1360, "2K": 1920, "4K": 3200}.get(cfg.BG_RESOLUTION.upper(), 1920)
        if h >= w:
            H = long_edge // 16 * 16
            W = round(H * w / h / 16) * 16
        else:
            W = long_edge // 16 * 16
            H = round(W * h / w / 16) * 16
        return f"{W}x{H}"

    def _fallback_size(self) -> str:
        w, h = _ratio()
        return "1024x1536" if h > w else "1536x1024" if w > h else "1024x1024"

    def generate(self, prompt, refs, dest, model):
        base = os.getenv(self.base_env, "").rstrip("/") or self.base_default
        headers = {"Authorization": f"Bearer {_key(*self.key_names)}"}
        size = self._size()
        for attempt in range(2):
            data = {"prompt": prompt, "size": size, "n": "1"}
            if model:
                data["model"] = model
            if os.getenv("IMAGE_QUALITY"):
                data["quality"] = os.getenv("IMAGE_QUALITY")
            if refs:
                files = [("image[]", (p.name, Path(p).read_bytes(), _mime(p))) for p in refs]
                r = requests.post(f"{base}/images/edits", headers=headers, data=data, files=files, timeout=TIMEOUT)
            else:
                r = requests.post(f"{base}/images/generations", headers=headers, json=data, timeout=TIMEOUT)
            if r.status_code == 400 and "size" in r.text.lower() and size != self._fallback_size():
                size = self._fallback_size()            # model only knows the standard sizes
                continue
            if r.status_code != 200:
                raise _fail(self.name, r)
            item = (r.json().get("data") or [{}])[0]
            if item.get("b64_json"):
                return _save_b64(item["b64_json"], dest)
            if item.get("url"):
                return _save_url(item["url"], dest)
            raise RuntimeError(f"{self.name} returned no image: {r.text[:600]}")
        raise _fail(self.name, r)


class OpenAICompatible(OpenAI):
    """Any provider that speaks the OpenAI Images API (set its base URL and key)."""
    name, default_model = "openai-compatible", ""
    key_names = ("IMAGE_API_KEY",)
    base_env, base_default = "IMAGE_API_BASE_URL", ""

    def generate(self, prompt, refs, dest, model):
        if not os.getenv("IMAGE_API_BASE_URL"):
            raise SystemExit("IMAGE_PROVIDER=openai-compatible needs IMAGE_API_BASE_URL (e.g. https://host/v1).")
        return super().generate(prompt, refs, dest, model)


class Replicate:
    """Any image model on replicate.com. Input names differ per model: set IMAGE_INPUT_KEY
    (the field for reference images) if the model's page uses another name."""
    name, default_model = "replicate", "google/nano-banana-pro"
    key_names = ("REPLICATE_API_TOKEN",)

    def generate(self, prompt, refs, dest, model):
        headers = {"Authorization": f"Bearer {_key(*self.key_names)}", "Prefer": "wait"}
        inp = {"prompt": prompt, "aspect_ratio": cfg.BG_ASPECT, "output_format": "png"}
        if refs:
            inp[os.getenv("IMAGE_INPUT_KEY", "image_input")] = [_data_uri(p) for p in refs]
        if ":" in model:   # owner/name:version
            url, body = "https://api.replicate.com/v1/predictions", {"version": model.split(":", 1)[1], "input": inp}
        else:
            url, body = f"https://api.replicate.com/v1/models/{model}/predictions", {"input": inp}
        r = requests.post(url, headers=headers, json=body, timeout=TIMEOUT)
        if r.status_code not in (200, 201):
            raise _fail("Replicate", r)
        pred = r.json()
        deadline = time.monotonic() + cfg.POLL_TIMEOUT
        while pred.get("status") not in ("succeeded", "failed", "canceled"):
            if time.monotonic() > deadline:
                raise TimeoutError(f"Replicate prediction {pred.get('id')} did not finish")
            time.sleep(cfg.POLL_INTERVAL)
            pred = requests.get(pred["urls"]["get"], headers=headers, timeout=60).json()
        if pred["status"] != "succeeded":
            raise RuntimeError(f"Replicate prediction {pred['status']}: {pred.get('error')}")
        out = pred.get("output")
        url = out[0] if isinstance(out, list) else out
        if isinstance(url, dict):
            url = url.get("url")
        return _save_url(url, dest)


class Fal:
    """Any image model on fal.ai. Set IMAGE_INPUT_KEY if the model wants another field name."""
    name, default_model = "fal", "fal-ai/nano-banana-pro/edit"
    key_names = ("FAL_KEY",)

    def generate(self, prompt, refs, dest, model):
        body = {"prompt": prompt, "aspect_ratio": cfg.BG_ASPECT, "num_images": 1, "output_format": "png"}
        if refs:
            body[os.getenv("IMAGE_INPUT_KEY", "image_urls")] = [_data_uri(p) for p in refs]
        r = requests.post(f"https://fal.run/{model}", headers={"Authorization": f"Key {_key(*self.key_names)}"},
                          json=body, timeout=TIMEOUT)
        if r.status_code != 200:
            raise _fail("fal", r)
        res = r.json()
        imgs = res.get("images") or ([res["image"]] if res.get("image") else [])
        if not imgs:
            raise RuntimeError(f"fal returned no image: {r.text[:600]}")
        return _save_url(imgs[0]["url"], dest)


class Kie:
    """Any image model on kie.ai. Its API only takes PUBLIC image URLs, so reference images are
    uploaded to a public file host (UPLOAD_PROVIDER) first — never use this with private photos."""
    name, default_model = "kie", "nano-banana-pro"
    key_names = ("KIE_API_KEY",)

    def generate(self, prompt, refs, dest, model):
        import kie_client
        import upload
        inp = {"prompt": prompt, "aspect_ratio": cfg.BG_ASPECT,
               "resolution": cfg.BG_RESOLUTION, "output_format": "png"}
        if refs:
            inp[os.getenv("IMAGE_INPUT_KEY", "image_input")] = [upload.public_url(p) for p in refs]
        url = kie_client.run(model, inp, label=dest.stem)
        return _save_url(url, dest)


PROVIDERS = {c.name: c for c in (Gemini, OpenAI, Replicate, Fal, Kie, OpenAICompatible)}
AUTO_ORDER = ["gemini", "openai", "replicate", "fal", "kie", "openai-compatible"]


# ---------------------------------------------------------------- selection
def resolve():
    """-> (provider instance, model) from IMAGE_PROVIDER / IMAGE_MODEL and the keys that are set."""
    want = (os.getenv("IMAGE_PROVIDER") or "auto").strip().lower()
    if want == "auto":
        found = [n for n in AUTO_ORDER if _key(*PROVIDERS[n].key_names)]
        if not found:
            raise SystemExit(
                "No image API key found. Put ONE of these in .env at the project root:\n"
                "  GEMINI_API_KEY (Google, Nano Banana) · OPENAI_API_KEY (GPT Image) · REPLICATE_API_TOKEN ·\n"
                "  FAL_KEY · KIE_API_KEY · or IMAGE_API_KEY + IMAGE_API_BASE_URL (OpenAI-compatible).")
        want = found[0]
    if want not in PROVIDERS:
        raise SystemExit(f"Unknown IMAGE_PROVIDER '{want}'. Use one of: auto, {', '.join(PROVIDERS)}.")
    cls = PROVIDERS[want]
    if not _key(*cls.key_names):
        raise SystemExit(f"IMAGE_PROVIDER={want} needs {' or '.join(cls.key_names)} in .env.")
    model = os.getenv("IMAGE_MODEL", "").strip() or os.getenv("CAROUSEL_MODEL", "").strip() or cls.default_model
    return cls(), model


def describe() -> str:
    """One line for doctor.py: which paid provider is configured, without raising."""
    want = (os.getenv("IMAGE_PROVIDER") or "auto").strip().lower()
    names = AUTO_ORDER if want == "auto" else [want]
    for n in names:
        cls = PROVIDERS.get(n)
        if cls and _key(*cls.key_names):
            model = os.getenv("IMAGE_MODEL") or os.getenv("CAROUSEL_MODEL") or cls.default_model or "(API default)"
            return f"{n} · {model}"
    return ""


if __name__ == "__main__":
    p, m = resolve()
    print(f"provider: {p.name}\nmodel:    {m or '(API default)'}\naspect:   {cfg.BG_ASPECT}  size: {cfg.BG_RESOLUTION}")
