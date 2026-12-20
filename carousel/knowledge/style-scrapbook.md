# Scrapbook Diary

Template `template-scrapbook.html`, plan `"template":"template-scrapbook.html"`. 1080x1350, all text rendered from code.
Sheet: `assets/styles/scrapbook.jpg`. A creator-diary look: paper, your own photos, marker notes, hand-drawn doodles.

## Rules
- Palette: butter #FBF1C7, pink #FF6DB3, blush #FFD3DC, maroon #6E1216, ink #171412, brown #3B2B29, paper #F4EFE4.
- Type: Inter Tight 900 (headlines), Gochi Hand (notes), Instrument Serif (body), Pinyon Script (step numbers only).
- One headline mixes sizes: small handwriting, huge words, small handwriting.
- Three to five doodles a slide. They are code, not pictures, and never cross text.
- Arc: cover (or collage) > pain > versus / step / home / notebook > cta (save + one comment keyword).
- Keep copy short. The layouts do not auto-shrink body text, so look at every slide.

## Layouts (`layout`) and fields
| layout | fields | assets |
|---|---|---|
| cover | title [hand, big, big, hand], subtitle, accent (2 = pink second line), focus | photo |
| collage | title [big, big, hand "vs", big, big], subtitle (short) | paper, photo |
| pain | title [top text, lower text], shout, note | photo |
| versus | heading, old/new {claim, points[3], result} | paper |
| step | step, title [one], intro, bullets (up to 4), note | paper, photo |
| home | num, title [2 lines], callouts (up to 4, 3 words max), note | photo |
| notebook | num, title [one], body, note, foot | photo, notebook, inset |
| cta | title [hand, big, big], body, keyword | paper, photo |

`assets` is a name to path map (relative to `carousel/`), per slide or plan level.
Plan level: `tape1`, `tape2`, `tape3`.

## Pictures
`assets/scrapbook/library/`: `INDEX.md` (ids and pin links), `catalog.json`, `contact-sheet.jpg`, `img/`, `cut/`.
`CAROUSEL_LIB=scrapbook python scripts/cutout_library.py find|cut|add|label ...`
All items are from Pinterest with unknown rights: say so before one goes into a post, and prefer the user's own photos.
Ask for the image source before any new search.
