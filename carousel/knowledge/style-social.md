# Social-format styles

Six templates, all text drawn by code. Per slide: `headline`, `subtitle`; long text shrinks to fit.
A new line inside a value is kept. Plan level: `template`, `handle`, `slides`. They do not use `content` chart blocks.

| template | extra fields |
|---|---|
| `template-editorial.html` | `kicker` (section name), `caption` (body copy), `assets.photo` |
| `template-story.html` | `kicker` (defaults to "Part N"), `assets.photo`. One idea per part, in order: setup, tension, turn, result |
| `template-notes.html` | `items` (list of strings, drawn as a checklist), `hero_word` (highlighted), `kicker` (date line) |
| `template-microblog.html` | plan `display_name`; `assets.avatar`, `assets.photo`. Keep each post short. It is your own post card: never present it as a real post by someone else |
| `template-photodump.html` | `assets.p1`, `p2`, `p3` (1 = full bleed, 2 or 3 = tilted prints). `headline` is the caption |
| `template-bold.html` | `number` (shown huge), plan `palette` as a list of [background, text] pairs |

`assets` is `{name: path}`, per slide or plan level; paths are absolute or relative to `carousel/`.
Do not run `localbg` for these: `render`, then `export`.
