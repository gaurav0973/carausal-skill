"""Config for the Instagram Carousel Generator (standalone kit build).

Self-contained: no dependency on any parent project. Drop the `carousel/` folder
into any project and the scripts run. Free path: everything local. Paid path: any image
model (Gemini / Nano Banana, OpenAI GPT Image, Replicate, fal.ai, kie.ai, OpenAI-compatible)
with the user's own key from a .env file.
"""
import os
from pathlib import Path

CAROUSEL_ROOT = Path(__file__).resolve().parent.parent   # .../carousel
PROJECT_ROOT = CAROUSEL_ROOT.parent                       # where the user drops .env

# Load KIE_API_KEY (and other vars) from a .env file if python-dotenv is installed.
try:
    from dotenv import load_dotenv
    for _env in (PROJECT_ROOT / ".env", CAROUSEL_ROOT / ".env"):
        if _env.exists():
            load_dotenv(_env)
            break
except Exception:
    pass  # dotenv optional; env vars still work

# --- Paths ---
ASSETS_DIR = CAROUSEL_ROOT / "assets"
KNOWLEDGE_DIR = CAROUSEL_ROOT / "knowledge"
RUNS_DIR = CAROUSEL_ROOT / "runs"
OUTPUT_DIR = CAROUSEL_ROOT / "output"
TEMPLATE = CAROUSEL_ROOT / "scripts" / "template.html"
# The single bundled style reference (swap this file to change the look — ONE only).
STYLE_REFERENCE = ASSETS_DIR / "carousel-style-reference.jpg"

# --- Output canvas: Instagram carousel 4:5 (1080x1350) ---
CANVAS_W = int(os.getenv("CAROUSEL_W", "1080"))
CANVAS_H = int(os.getenv("CAROUSEL_H", "1350"))
RENDER_SCALE = int(os.getenv("CAROUSEL_RENDER_SCALE", "2"))

# --- PAID background generation: any image model (see image_providers.py) ---
# IMAGE_PROVIDER (auto | gemini | openai | replicate | fal | kie | openai-compatible),
# IMAGE_MODEL and the provider's own key are read from .env by image_providers.py.
KIE_API_KEY = os.getenv("KIE_API_KEY", "")                 # only for IMAGE_PROVIDER=kie
KIE_BASE_URL = os.getenv("KIE_BASE_URL", "https://api.kie.ai")
BG_ASPECT = os.getenv("CAROUSEL_BG_ASPECT", "4:5")
BG_RESOLUTION = os.getenv("CAROUSEL_BG_RESOLUTION", "2K")   # 1K | 2K | 4K
WORKERS = int(os.getenv("CAROUSEL_WORKERS", "3"))
STYLE_REFERENCE_URL = os.getenv("CAROUSEL_STYLE_REFERENCE_URL", "")
UPLOAD_PROVIDER = os.getenv("UPLOAD_PROVIDER", "catbox")    # catbox | 0x0 (public host, kie.ai only)

# --- Polling (async providers: kie, replicate) ---
POLL_INTERVAL = float(os.getenv("POLL_INTERVAL", "6"))
POLL_TIMEOUT = float(os.getenv("POLL_TIMEOUT", "900"))
