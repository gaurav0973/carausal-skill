---
name: carousel-studio
description: >
  Make finished Instagram carousels (1080×1350, 4:5). The starting point for all 4 carousel formats
  in this kit: style sheet carousels in 12 bundled looks (Midnight, Archival, Chalk-on-Ground, Papercut, Scrapbook Diary, Halftone, Editorial
  Magazine, Story Path, Notes App, Microblog, Photo Dump, Bold Numbers), free ($0,
  rendered locally) or paid (AI photos from the sheet via Higgsfield), or the user's OWN photos in
  editorial layouts; and it hands off to the engaging (talking), seamless (one big picture) and $0
  OpenCode skills. Text is always code-rendered, facts are verified, company logos are real. Use when
  the user says "make a carousel", "make me a carousel", "Instagram carousel", "style sheet carousel",
  "turn this into a carousel", "carousel for my business", "/carousel-studio", or uploads photos for a post.
---

# Carousel Studio

Everything lives in `carousel/` (next to this project's `.claude/`). The user should only answer a few
questions and approve once. **You do all the work.**

## Start here · which of the 4 carousel styles?
This kit has 4 carousel styles. If the user only says "make me a carousel" (no style named), ask ONE
question first (`AskUserQuestion`), then go:

1. **Style sheet carousel**: one of 12 looks from the gallery (§2): Midnight, Archival, Chalk, Papercut, Scrapbook Diary, Halftone,
   Editorial Magazine, Story Path, Notes App, Microblog, Photo Dump, Bold Numbers.
   Free (text in code) or paid. Stay in this skill, continue at §0.
2. **Engaging carousel** — 5 video slides that tell a story out loud (voice + their own music + real
   photos and clips). Best for brand and business stories. $0. → use the **engaging-carousel** skill.
3. **Seamless carousel** — one big picture across 5 slides: their own photos cut out, props crossing
   from slide to slide. $0, Mac and Windows. → use the **seamless-carousel** skill.
4. **$0 with no Claude at all** — the style sheet carousel made by a free open model (GLM 5.3 Flash)
   inside OpenCode. → use the **zero-dollar-carousel** skill to install and set it up.

If they already named one ("an engaging carousel about my bakery"), skip the question.
**Running inside OpenCode or on a non-Claude model?** You are the $0 route: style sheet mode, Free path
only, never mention Higgsfield or any paid option.

## 0 · First run in a project (silent, once)
**On Windows** use `python` wherever this file says `python3`. The Apple Vision cutouts in `carousel/`
need macOS: say so before offering them, and pick layouts that need no cutout. The seamless carousel
works on Windows with its own cutout model.
The engaging carousel has its own one-time setup:
`bash .claude/skills/engaging-carousel/scripts/setup.sh` (needs Node 22+ and ffmpeg; ask before
installing either; on Windows it runs in Git Bash).

1. `python3 carousel/scripts/doctor.py` — if it says NOT READY, run it with `--fix` and re-check.
   (Needs Python 3.9+. If `python3` is missing, tell the user to install it from python.org.)
2. If `carousel/profile.json` exists, you already know this user — greet them by handle, confirm it is
   still right, and skip the questions it answers.

## 1 · Ask these questions (one `AskUserQuestion` round where possible, then wait)
1. **Instagram handle** — e.g. `@brightsmile.dental`. Also ask for a short footer line / tagline (optional).
2. **Niche / business** — what they do and who for (e.g. "roofing, Austin TX, homeowners").
   This decides the voice, the examples, and which styles you suggest.
3. **Topic** — one line, or a pasted script/notes. If they have none, propose 3 topics that fit the niche
   and let them pick.
4. **Do you have your own photos for this?**
   - **Yes → Own-photos mode** (§3). Ask them to either drag the files/folder into this chat (paths
     appear in the message) or drop them into `carousel/my-images/inbox/`, then say "done".
   - **No → Style-sheet mode** (§2).
5. **Facts** — "Should I research and fact-check this, or will you give me the facts?"
6. **Slides** — 5, 6 or 7 (default 6).
7. **Logo** — if the topic names a company/product, you will use its real logo; if it's about *their*
   business, ask them for their logo file (optional).

Save the answers to `carousel/profile.json` (`handle`, `tagline`, `niche`, `logo`, `default_style`,
`default_mode`) so the next carousel starts faster.

## 2 · Style-sheet mode (no photos of their own)
1. Run `python3 carousel/scripts/gallery.py` — it opens **STYLES.html**, a numbered gallery of every style
   sheet with a real example. Recommend 1–2 styles for their niche (use `best_for` in
   `carousel/styles.json`) and ask them to pick a number.
2. Ask **Free ($0) or Paid?**
   - **Free:** imagery comes from `free_images` in styles.json (local painter, or freely-licensed
     Wikimedia photos via `fetch_photos.py`, always credited). Costs nothing.
   - **Paid:** AI images painted from that style's sheet, with **whatever image AI the user has a key
     for**: Google Gemini / Nano Banana, OpenAI GPT Image, Replicate, fal.ai, kie.ai, or any
     OpenAI-compatible API. They put ONE key in `.env` (see `.env.example`; `IMAGE_PROVIDER=auto` picks
     it up, `IMAGE_MODEL` chooses the model) and you run `carousel_run.py generate`. Check which one is
     set with `python3 carousel/scripts/image_providers.py`. If the **Higgsfield** connector is
     connected in this Claude you may use it instead (upload the sheet + logo as `image_references`).
     Preflight the cost (look up the current price of that provider's model; never guess), tell them
     the total, and **never spend anything before they say "go"**. Even on the paid path,
     headlines/numbers are rendered by the template on top — the AI paints the picture only.
3. Continue at §4.

## 3 · Own-photos mode (their photos)
1. Import: `python3 carousel/scripts/import_images.py <set-name> <paths or folder>` (no paths → the
   inbox). It converts iPhone HEIC, fixes rotation, cuts out each subject (free, on-device), and writes
   `carousel/my-images/<set-name>/manifest.json` (subject box, empty side, busy areas, accent colours).
2. Read the manifest and pick a layout per photo from `own_layouts` in styles.json using
   `carousel/knowledge/style-own.md` (e.g. subject to one side + calm wall → `editorial`; person centred
   → `orbit`; no person → `editorial`/`punch`). Use `"template":"template-own.html"`, `"theme":"own"`,
   and per slide `bg_file` = the photo, `subject_file` = its cutout, `layout` = the choice.
   Accent colours come from the photo (manifest `accent_candidates`) — never invented.
3. Their photos are private: they stay in `carousel/my-images/`, are never uploaded anywhere, and never
   go into a paid generation unless the user explicitly asks.
4. Continue at §4.

## 4 · Plan → approval → build
1. Write the copy with `knowledge/structure.md`, `hooks.md`, `ctas.md` (hook → one idea per slide → CTA),
   in the voice of their niche. Verify every number from a primary source (`data-and-screenshots.md`);
   company/product topics get their real logo (`logos.md`).
2. Show the full plan — every slide's text, visual, photo/layout, and (paid) the credit cost — and **wait
   for approval**.
3. Build: `python3 carousel/scripts/carousel_run.py init "<topic>"` → write `plan.json` (plan-level
   `handle`, `tagline`, `template`, `theme`, `logo`) → free: fetch/paint images, `render`, `export`;
   paid: `generate`, `render`, `export`.
4. Own-photos mode: run `python3 carousel/scripts/check_own.py <run>` (text inside the frame, no overlaps,
   readable contrast on the real pixels) and fix anything it flags. Then, for every mode, **look at every
   exported slide** before showing it (overlaps, clipped text, faces covered, numbers
   hidden, text on busy areas). Fix and re-render until clean.
5. **Open the preview**: run `python3 carousel/scripts/preview.py carousel/output/<slug>` in the background
   (Bash `run_in_background`; it is a small local server). It opens `http://localhost:8765/` in the user's
   browser with every slide and a **Download all (.zip)** button. Give them the link, a caption + hashtags.
   Cobalt motion loops: pass the run's `motion` folder too. `--all` shows every past carousel.

## Image searches in free mode: ask for the source first
Before ANY image search on the free path (photos, cutouts, textures, references, any style), ask with
`AskUserQuestion` and wait:
- **Pinterest**: search Pinterest in the user's Chrome (Claude in Chrome). Show the candidates and let the
  user pick. If Pinterest needs a login, the user signs in themselves. No bulk scraping.
- **Free-licence sources** (what the kit uses now): Wikimedia Commons via `fetch_photos.py`, credited.
- **Own pictures**: the user supplies them.

Ask once per carousel and use that answer for all of its searches; ask again for the next carousel.
When offering Pinterest, say that most pins belong to other people, so posting them can draw a copyright
claim; keep the source link of each pin used. This overrides the Wikimedia defaults elsewhere in this file.

## Rules for every carousel
- **Text is code, never AI.** Headlines, numbers, captions and handles are rendered by the template.
- **5–7 slides, one idea per slide**, and the middle of every slide carries a visual (chart, stat,
  screenshot, photo subject) — never empty.
- **Verify every number** from a primary source; attribute screenshots ("via …") and credit photos.
- **Real logos only** for companies/products (`fetch_logo.py`); on paid generation, upload the logo as
  a reference image AND describe it in the prompt.
- **ONE style sheet per carousel**, and follow that style's own rules (its row + specifics below).
- **Approve before anything paid.** Nothing costs money until the user says "go".

## Adding a new style
When the user asks to add a new style or hands over a style sheet to turn into one, use the
**add-carousel-style** skill: it asks what it needs, builds, tests, and registers the style everywhere.
`carousel/style-references.jpg` shows 4 slides of every style in the gallery, one numbered row each.

## The style library — pick ONE style per carousel
Every sheet lives in `carousel/assets/styles/`; its rules are in `carousel/knowledge/style-<name>.md`
(where one exists) and its chart colours in `carousel_charts.THEMES` / `scripts/themes/<name>.json`.
| style | plan settings | reference sheet | look |
|---|---|---|---|
| **Midnight Bioluminescent** (default) | `"template":"template.html"`, `"theme":"midnight"` | `assets/styles/midnight.jpg` | void-black meadow lit from inside, everything glass, backgrounds painted locally by `carousel_localbg.py` |
| **Archival Swiss Poster** | `"template":"template-archival.html"`, `"theme":"archival"` | `assets/styles/archival.jpg` | bone paper, brick-red block, oversized clipped headline crossing one hard seam, a real photograph per slide |
| **Chalk-on-Ground Editorial** | `"template":"template-chalk.html"`, `"theme":"chalk"` | `assets/styles/chalk.jpg` | overhead lawn photo, hand-drawn chalk capitals lying on the grass, one yellow-outline accent word, heavy vignette, "FROM A Creator FOR A Creator" lockup |
| **Halftone Cutout** | `"template":"template-halftone.html"` | `assets/styles/halftone.jpg` | dotted cutouts, newsprint, neon grounds; spec `knowledge/style-halftone.md` |
| **Papercut Collage** | `"template":"template-papercut.html"` | `assets/styles/papercut.jpg` | scrapbook paper, torn scraps, tape, clips, black-and-white cutouts; spec `knowledge/style-papercut.md` |
| **Scrapbook Diary** | `"template":"template-scrapbook.html"` | `assets/styles/scrapbook.jpg` | paper or own photos, heavy lowercase sans + marker handwriting, pink stars and doodles, taped prints, notebook; spec `knowledge/style-scrapbook.md` |
| **Editorial Magazine** | `"template":"template-editorial.html"` | `assets/styles/editorial.jpg` | Cream paper, big serif headline, italic standfirst, ruled masthead and folio, one photo per slide if wanted. Spec `knowledge/style-social.md` |
| **Story Path** | `"template":"template-story.html"` | `assets/styles/story.jpg` | Deep navy or a shaded photo, numbered parts, one gold path that runs across the whole set and fills as you swipe. Spec `knowledge/style-social.md` |
| **Notes App** | `"template":"template-notes.html"` | `assets/styles/notes.jpg` | Looks like a phone note: yellow back button, date line, bold title, checklist circles, one highlighted word. Spec `knowledge/style-social.md` |
| **Microblog** | `"template":"template-microblog.html"` | `assets/styles/microblog.jpg` | One text post per slide on a white card with name, handle and avatar. Spec `knowledge/style-social.md` |
| **Photo Dump** | `"template":"template-photodump.html"` | `assets/styles/photodump.jpg` | Your own photos, full-bleed or as two or three tilted prints, with a handwritten caption. Spec `knowledge/style-social.md` |
| **Bold Colours and Big Numbers** | `"template":"template-bold.html"` | `assets/styles/bold.jpg` | A different loud solid colour on each slide, a huge number and a heavy uppercase headline. Spec `knowledge/style-social.md` |

The chart palette follows `theme` automatically (`carousel_charts.use_theme`).


**Cutout libraries** (look here by text before any new search): `carousel/assets/papercut/library/` for
Papercut and Halftone, `carousel/assets/scrapbook/library/` for Scrapbook Diary. See each style's spec.


### Archival specifics
- **Brick red is structure**: full-width blocks and bar fills only, *never* type. **All type is bone
  white** (deep ink on paper). Hierarchy is weight and opacity, never colour.
- **One hard seam per slide** — set `seam` (px) per slide, and *vary it across the set*. The colour
  block ends at the seam; the photograph starts there. Only the headline crosses it.
- **The headline is one lowercase word**, auto-fitted to `head_overflow` × the plate width (1.05–1.35)
  so it always clips at both edges; `head_cross` (0.2–0.35) is how much of it falls below the seam.
- **Every slide needs its own photograph.** Never reuse one across slides — the sheet says the
  photograph supplies every other colour. Fetch freely-licensed ones with
  `python3 carousel/scripts/fetch_photos.py carousel/assets/photos/<set> "<search>" ...` (Wikimedia
  Commons; public-domain and CC only, credits written to `credits.json`), set each slide's `bg_file`
  to the photo, and put its credit in `meta3` — the slide prints it in the **Archive** field.
- Metadata fields: `meta1` (Location), `meta2` (Date), `meta3` (Archive); footer uses `handle`
  (Designer), `tagline` (Series), `brand_label` (Format).
- Data panels are **deep ink over the photograph** — that is what keeps "all type is bone white" true.


### Chalk specifics
- **All lettering is chalk white.** ONE accent word (`hero_word`) may break to highlight yellow, and only as an
  OUTLINE. **Muted red exists only in the footer lockup** ("FOR A"). The greens come from the photo, never the UI.
- **The headline is stacked lines lying on the ground**: set `lines` (or `headline` split on " / "); the block is
  rotated (`tilt`, alternate its sign across the set) and tilted in perspective (`pitch`). Letters are jittered by `seed`.
- **Proof is chalk drawn on the grass**, no panels: stats/bars/charts sit on a soft shadow pool; screenshots are
  prints lying on the ground. A tall proof automatically shrinks the lettering.
- **One top-down lawn photo per slide** — fetch with species names ("Zoysia lawn", "Agrostis lawn"); crop with
  `bg_focus` + `bg_zoom`; credit in `meta3`.
- Lockup text: `lockup` (plan or slide), default ["FROM A","Creator","FOR A","Creator"].
- Logo on the hook: `logo` + `logo_mode` ("chalk" redraws a logo's white shapes in chalk; "silhouette"; "color").
- Full spec: `carousel/knowledge/style-chalk.md`.




## Shared tools for photo styles
- `python3 carousel/scripts/fetch_photos.py <dir> "<search>" …` — freely-licensed Commons photos at 3840px
  (override with `CAROUSEL_PHOTO_WIDTH`), credits in `credits.json`.
- `python3 carousel/scripts/cutout.py <photo> [<out.png>]` — subject cutout with Apple's on-device Vision model
  (free, ~4s, macOS 14+). Same size as the photo, so templates stack photo → headline → cutout.
- Templates may read any slide/plan field via `__SLIDE_JSON__` / `__PLAN_JSON__`; `__SUBJECT__` and `__LOGO__`
  embed `subject_file` and `logo`.

## Reference — Midnight workflow (all local, all free)
1. **Init** — `python3 carousel/scripts/carousel_run.py init "<topic>"` → a run folder + starter plan.
2. **Content** — write/verify the copy and the per-slide `content` blocks (below). Arc = hook →
   body (one idea/slide, ≥1 real screenshot or chart) → CTA. Keep to 5–7 slides.
3. **Scenes** — give each slide a `bg_scene` (see the table below) so neighbouring slides differ.
4. **Screenshots** — capture real charts/posts into `carousel/assets/shots/` (see "Screenshots").
5. **Build** — `python3 carousel/scripts/carousel_run.py build <run>` = paint backgrounds locally →
   render 1080×1350 PNGs → export to `carousel/output/<slug>/`.
6. Open the slides for review; also draft a caption + hashtags.

Individual steps: `localbg` (paint only, `--force` to repaint), `render`, `export`.
Don't like a background? Change that slide's `bg_seed` or `bg_scene` → `localbg <run> --force`.

## Local background painter (`carousel_localbg.py` + `bg_local.html`)
Procedural canvas art: void-black field, a teal plume emitted from *inside* the scene, silhouette
flora (queen anne's lace, dandelion clocks, seed spikes, grass) with rim light that fades along
each stem, starfield, drifting spores, tiny amber florets, vignette, film grain. Seeded — the same
`bg_scene` + `bg_seed` always paints the identical image. ~1s per slide.

| scene | look | use for |
|---|---|---|
| `deep-bloom` | bloom low-centre, deep flora standing in it | the signature slide, hooks |
| `far-field` | wide, quiet, mostly black sky | long headlines |
| `starfield` | near-empty black + stars | one big statement |
| `dandelion` | hero dandelion clock catching the light | one big idea |
| `amber-meadow` | tiny warm amber florets in front | the CTA / warmest slide |
| `mist` | horizontal haze drifting through the light | calm body slides |
| `close-flora` | tall out-of-focus stems in front, light behind | most depth, data slides |

`python3 carousel/scripts/carousel_localbg.py --preview` renders one PNG per scene to compare.
Fine-tune any slide with `bg_tweak` (`bloom{x,y,r,intensity}`, `flora{density,height}`, `horizon`,
`stars`, `spores`, `mist`, `amber`, `topGuard`, `grain`).

## plan.json
**Plan level:** `slug, topic, template, handle` (footer left), `tagline` (footer middle),
`brand_label` (footer right), `canvas`, `slides`.

**Per slide:** `index, role (hook|body|cta), topic_tag` (glass chip, top-left), `kicker`,
`headline` (light serif), `hero_word` (**the** glass capsule; "" hides it), `subtitle` (glass
caption pill), `content` (below), `cta_pill` + `cta_soft` (bright frosted button, e.g. "Join
waitlist" + "now"), `microcopy` (small fog-gray line under it), `bg_scene`, `bg_seed`, `bg_tweak`,
`bg_file`, `out_file`. `image_prompt` is only used by the optional paid path.

### content types (rendered by `carousel_render.build_content`, all in glass)
**Charts** (SVG, from `carousel_charts.py` — vector-crisp at 2x):
- **line** (trend over time): `{"type":"line","title":"…","x_labels":["2010",…],"series":[{"label":"…","values":[…]},{"label":"…","values":[…],"muted":true}],"unit":"","note":["…"]}`
- **column** (magnitude across categories): `{"type":"column","title":"…","unit":"","items":[{"label":"Solar PV","value":0.043,"highlight":true}],"note":["…"]}` — a label may contain `\n` to break onto two lines
- **dumbbell** (before → after): `{"type":"dumbbell","title":"…","from_label":"2010","to_label":"2024","items":[{"label":"Solar PV","from":0.417,"to":0.043}],"note":["…"]}`
- **meter** (one ratio against a limit): `{"type":"meter","title":"…","value":8.75,"max":100,"unit":"%","value_label":"8.7%","cap_label":"of all electricity","left":"…","right":"…"}`

**Chart colour rule — identity is never carried by hue here.** The style sheet allows only teal
(as light), moon white and fog gray, so there is no categorical palette. Use **emphasis** (the series
that matters is lit teal, the rest fog gray — the muted line is also dashed, so identity survives
CVD and grayscale) or the validated single-hue teal ramp for magnitude. Two or more series always get
a legend whose key is a *mark*, never coloured text. Label selectively — the endpoint or the extreme,
never a number on every point. Gridlines are solid hairlines; never a second y-axis.

**Other blocks:**
- **image** (real screenshot — the star): `{"type":"image","src":"assets/shots/x.png","caption":"…","source":"via anthropic.com"}`
- **hero** (big cutout floating on the scene): `{"type":"hero","src":"…","caption":"key stat"}` — pair with `"layout":"hero"`
- **bars**: `{"type":"bars","title":"…","unit":"%","items":[{"label":"…","value":43.3,"highlight":true}],"note":["…","Source: …"]}` — fills glow teal, numbers stay white
- **stats**: `{"type":"stats","title":"…","items":[{"value":"$5","label":"input","delta":"+12% vs 2024","spark":[…12 values…]}],"note":["…"]}` — `spark` adds a sparkline with a lit current point
- **dial**: `{"type":"dial","title":"…","segments":["Low","Medium","High"],"on":[1],"left":"…","right":"…","note":["…"]}`
- **chips**: `{"type":"chips","items":["…","…"]}`

Prefer a **real screenshot** for the "scoop" slides; use bars/stats when no clean screenshot exists.
Dark screenshots sit best in this style — crop light ones tight or redraw them as bars/stats.

## Logos (`carousel/scripts/fetch_logo.py`)
```
python3 carousel/scripts/fetch_logo.py --list "<Company>"
python3 carousel/scripts/fetch_logo.py carousel/assets/logos "<Company>" [--pick N --as <slug>]
```
SVG + transparent PNG from Wikimedia Commons, source/licence in `assets/logos/logos.json`. Check the
PNG is the current mark. Local path: place the file in the slide (mono in the style's type colour by
default; full colour only inside a card/chip). Paid path: upload the PNG as a second reference image
and name it in the prompt ("reference 2 is the official <X> logo — reproduce exactly, don't redraw").
See `carousel/knowledge/logos.md`.

## Screenshots (`carousel/scripts/capture.py`)
```
python3 carousel/scripts/capture.py "<url>" carousel/assets/shots/out.png --selector "figure img"
python3 carousel/scripts/capture.py "<url>" carousel/assets/shots/out.png --clip x,y,w,h --scale 2
```
`capture.py` spoofs a real user-agent + hides the automation flag (many sites block plain headless),
dismisses cookie banners, and scrolls to trigger lazy content.
- Find the region by listing large `svg,canvas,img,figure,table` blocks and reading
  `getBoundingClientRect()` + `window.scrollY`; `page.screenshot(clip=…)` clips *within the
  viewport*, so set a tall viewport before clipping below the fold, then clip at scale 2.
- Bot-protected / login-gated sites (e.g. X): use the interactive Claude Browser to find the
  region, then reproduce it with `capture.py`.
- Always set `caption` + `source`.

## Brand / look (`carousel/scripts/template.html`)
Void black `#08080A`, ash `#1A1B1E`, moon white `#FFFFFF`, bioluminescent teal `#3FBFB2`
(light only), ember amber `#E9A33C` (scene flora only), fog gray `#7C7C82`.
Headline + capsule = Cormorant Garamond Light; everything else = Inter.
The glass material is five CSS vars (`--glass-tint/-fill/-edge/-blur/-shadow`) — edit those and
every surface re-skins at once. Full detail in `carousel/knowledge/glass-and-brand.md`.

Alternate templates: `"template":"template-pastoral.html"` (the previous soft-pastoral look) or
`"template-90s.html"` (aged film). The style reference is
`carousel/assets/carousel-style-reference.jpg` — swap that ONE file to change the look.

## Optional PAID backgrounds (any image AI) — only if the user asks
Copy `.env.example` to `.env` at the project root and put the key of the user's image AI in it
(`GEMINI_API_KEY`, `OPENAI_API_KEY`, `REPLICATE_API_TOKEN`, `FAL_KEY`, `KIE_API_KEY`, or
`IMAGE_API_KEY` + `IMAGE_API_BASE_URL` for any OpenAI-compatible service). Optional: `IMAGE_PROVIDER`
to force one, `IMAGE_MODEL` for a specific model. Fill each slide's `image_prompt`, then
`carousel_run.py generate <run>` (4:5, the style sheet + logo sent as reference images) → `render` →
`export`. Every provider except kie.ai receives the images directly; kie.ai needs them on a public host,
so never use kie with the user's private photos. If a provider says a model no longer exists, set
`IMAGE_MODEL` to a current one from its docs. Never spend credits before the user says go.
