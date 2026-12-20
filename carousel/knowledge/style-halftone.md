# Halftone Cutout

Template `template-halftone.html`, plan `"template":"template-halftone.html"`. 1080x1350, text rendered from code.

## Look
- Flat ground per slide (`bg`: news, yellow, pink, black) with a halftone dot wash; vary it across the set.
- Tall condensed headline (`title`: lines) on alternating black and white strips. `title_size`, `title_y` optional.
- Black-and-white dotted cutouts with white borders, newspaper scraps, one or two large pictures per slide.

## Slide fields
- `cuts`: `[{src, x, y, w, rot, flip, z}]`, src relative to `carousel/` (usually `assets/papercut/library/cut/<id>.png`).
- `blocks`: `[{x, y, w, h, rot, kind, html, z}]`, kind = card | type | big | plain.
- `source`: small credit line.

No topic text is hard-coded, so it works for any subject. Positions are set by hand: look at every render.
Pictures come from the cutout library (see `style-papercut.md`). Its Pinterest items have unknown rights:
say so before one goes into a post.
