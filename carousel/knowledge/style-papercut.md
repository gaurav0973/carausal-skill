# Papercut Collage

Template `template-papercut.html`, plan `"template":"template-papercut.html"`. 1080x1350, all text rendered from code.

## Look
- One paper per slide (`paper`: lilac, grid, cream, kraft, pink); vary it across the set.
- Ransom-note headline (`title`: list of lines). Torn scraps, tape, binder clips, stars.
- Photo cutouts (`subject_file`) are black and white with a white border. No Mac needed:
  use a picture with a flat backdrop and key it with Pillow/numpy, or a ready transparent PNG.
- Use only pictures the user owns, supplied for this use, or that are freely licensed.

## Layouts (`layout`, one per slide)
| layout | fields |
|---|---|
| hook | title, bubble, subtitle, subject_file |
| tokens | title, subtitle, pieces[3] |
| attention | title, subtitle, note |
| predict | title, subtitle, bars [[label, percent]] x3, note |
| training | title, subtitle, note |
| verify | title, subtitle, note, subject_file |

All slides take `source` (small credit line). The attention, tokens and training layouts contain
topic-specific words (sentence, token rule, parameter counts) written for the LLM explainer:
edit those in the template before reusing it for another topic.

## Cutout library (check here before searching for new pictures)
`assets/papercut/library/`: `INDEX.md` (id, description, pin link), `catalog.json`, `contact-sheet.jpg`.
- Find by text, without opening images: `python carousel/scripts/cutout_library.py find <word>`
- Make a transparent PNG: `... cut <id>` (result in `library/cut/`; use it as `subject_file`)
- Add new pictures (ask the source and download permission first): `... add <list.txt>`, look once, then `... label <labels.json>`
- All current items are from Pinterest with unknown rights: say so before one goes into a post.
