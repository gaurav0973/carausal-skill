---
name: add-carousel-style
description: >
  Add a NEW style (look) to the carousel kit's gallery: asks the user for the reference and the details it
  needs, builds the template, test-renders and checks it, and only after the user approves registers it
  everywhere (styles.json, the STYLES.html gallery, style-references.jpg, the carousel-studio skill,
  README.md). Use ONLY when the user explicitly asks to add, create, make or import a new carousel style,
  look or template ("add a new style", "make this a style", "/add-carousel-style", hands over a style
  sheet or a carousel they want copied as a style). Not for making a carousel in an existing style
  (use carousel-studio).
---

# Add a carousel style

Project root = the folder holding `.claude/` and `carousel/`. On Windows use `python`, and set
`PYTHONUTF8=1` if a script reports a text-encoding error. The detailed craft (reading a sheet, turning
rules into CSS, chart themes, the usual faults) is in `carousel/knowledge/new-style-from-a-sheet.md`:
read it before step 3.

## 1 · Check it doesn't exist already
Read `carousel/styles.json` (12+ styles) and look at `carousel/style-references.jpg`. If an existing
style already gives this look, say which one and ask whether they still want a new one.

## 2 · Ask (one `AskUserQuestion` round, then wait)
1. **The look**: an image or style sheet (drag it into the chat, or a file path), a link (Pinterest,
   Behance, Instagram post), or a description in words. Several examples beat one.
2. **Name**: what the gallery should call it (suggest one from the look).
3. **Best for**: which niches or topics it suits (used to recommend it later).
4. **Pictures**: none (type and shapes only) / the user's own photos / free-licence photos (Wikimedia) /
   Pinterest via their Chrome / paid AI.
5. **Slide types it must handle**: text only, photos, charts/stats, checklists, screenshots, a CTA.
6. **Must-haves** (optional): exact colours, fonts, handle placement, anything it must never do.

Then a second short question only if the reference leaves gaps (e.g. what goes on the last slide).
**Links**: open them with Claude in Chrome and look; the user signs in themselves if a login is needed.
Save what you study (screenshot or their file) to `carousel/assets/styles/<id>-source.<ext>` as the sheet
for the paid path. Never copy someone else's logos, characters or photos into the template: rebuild the
*look* (layout, type, colour, texture) with your own code and free or user-supplied pictures.

## 3 · Write the spec, then the template
1. `carousel/knowledge/style-<id>.md`: palette (hex), type, slide anatomy, the rules as absolutes, the
   per-slide fields, where pictures come from (follow new-style-from-a-sheet.md §1–3).
2. `carousel/scripts/template-<id>.html`, 1080×1350. Start from the closest template:
   text-led → `template-notes.html` / `template-bold.html`; photo-led → `template-editorial.html` /
   `template-photodump.html`; paper/collage → `template-scrapbook.html`. Keep these rules:
   - All script inside `(() => { ... })();`: one page renders every slide, so top-level names collide.
   - Read fields from `__SLIDE_JSON__` / `__PLAN_JSON__` and pictures from `__ASSETS__` (`assets: {name: path}`).
   - Every text block auto-shrinks to fit (copy `fit()` from `template-notes.html`); set
     `window.__ready = false` at the start and `true` after fonts load and layout is done.
   - Escape every user string (`esc()`); text is always code, never part of a picture.
   - Handle, slide number and a swipe cue on every slide; a clear last (CTA) slide.

## 4 · Test, look, fix
1. `python carousel/scripts/carousel_run.py init "<id>-test"`, then write its `plan.json` with
   `"template": "template-<id>.html"`, the user's handle, and 5 slides: a hook, two normal slides, one
   with far too much text, and a CTA. Use the pictures route they chose.
2. `python carousel/scripts/carousel_render.py <run>` (not `build`: that paints Midnight backgrounds).
3. **Read every slide PNG.** Fix clipped or overlapping text, text on busy areas, faces covered, the
   long-text slide spilling out. Re-render until clean.
4. Show them: `python carousel/scripts/preview.py <run>/slides` in the background (Bash
   `run_in_background`), which opens `http://localhost:8765/`. Ask: approve, or what to change. Loop on
   changes. **Nothing is registered before they approve.**

## 5 · Register (after approval)
1. `python carousel/scripts/style_sheet_row.py <id> "<Name>" <run> [--slides 1,2,3,5]`: makes
   `assets/styles/<id>.jpg`, `assets/styles/examples/<id>.jpg`, and adds (or replaces) its numbered row in
   `carousel/style-references.jpg`. Run it **after** step 2 below so the row number matches.
2. Add an entry to `carousel/styles.json` → `styles` (same fields as the others: `id, name, template,
   theme` (`"midnight"` unless you added a chart theme), `sheet, example, spec, look, best_for,
   free_images, paid_style`).
3. `python carousel/scripts/gallery.py --no-open` (rebuilds STYLES.html).
4. Update the docs, keeping the counts right:
   - `.claude/skills/carousel-studio/SKILL.md`: the style count and list in `description` and in "Start
     here", and a row in the style-library table (template, sheet, look, spec).
   - `carousel/knowledge/00-how-to-run.md`: the gallery list and the style-file row.
   - `README.md` (project root): the styles table and count.
5. Delete the test run folder (`carousel/runs/<id>-test…`) unless the user wants to keep it.

## 6 · Tell them
The style's number and name, that it's in STYLES.html and style-references.jpg, which pictures it uses,
and how to use it: `/carousel-studio`, then pick it by number.
