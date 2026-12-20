# 00 — How to run

The master flow (questions, the two modes, free vs paid, plan → approval → build) lives in
`.claude/skills/carousel-studio/SKILL.md`. Read that first; this folder holds the detail it points to:

| file | what |
|---|---|
| structure.md, hooks.md, ctas.md | writing the carousel |
| data-and-screenshots.md | proof: charts, stats, screenshots, fact-checking |
| logos.md | real company logos (free and paid paths) |
| backgrounds.md | Midnight's local painter and the paid any-image-AI path |
| glass-and-brand.md | Midnight style rules |
| style-chalk.md, style-papercut.md, style-scrapbook.md, style-halftone.md, style-own.md | per-style rules (Archival's are in SKILL.md) |
| style-social.md | Editorial Magazine, Story Path, Notes App, Microblog, Photo Dump, Bold Numbers |
| own-images-layouts.md | the 5 layouts for the user's own photos |
| new-style-from-a-sheet.md | the craft of turning a reference into a template (used by the add-carousel-style skill) |
| mascots.md | optional characters (off by default) |

## Styles in the gallery
Midnight, Archival, Chalk-on-Ground, Papercut, Scrapbook Diary, Halftone, Editorial Magazine, Story Path,
Notes App, Microblog, Photo Dump, Bold Numbers (`carousel/styles.json`). All 12 side by side:
`carousel/style-references.jpg`. New styles: the add-carousel-style skill.

## Checking and downloading
`python carousel/scripts/preview.py [folder | --all]` opens the slides at http://localhost:8765/ with a
**Download all (.zip)** button.

## Pictures
- Free mode: ask which source to use before any image search (rule in SKILL.md).
- Cutout library: `python carousel/scripts/cutout_library.py find <word>` then `cut <id>`.
  Scrapbook's library: the same commands with `CAROUSEL_LIB=scrapbook` set.
  Pinterest items have unknown rights.

## Windows
Use `python`, and set `PYTHONUTF8=1` if a script reports a text-encoding error.
