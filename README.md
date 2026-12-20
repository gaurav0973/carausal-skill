# Carousel Studio

*by Gaurav Maurya · see [LICENSE.md](LICENSE.md)*

Make finished Instagram carousels with Claude. You answer a few questions, approve a plan, and get
ready-to-post slides in your browser, with one button to download them all.

It's free by default. Pictures come from your own photos, free-to-use sources, or are drawn by the
computer, and all text is added cleanly, so it's always sharp and spelled right.

---

## How to make a carousel

1. Open Claude Code in this folder.
2. Type **`/carousel-studio`** (or just say "make me a carousel").
3. Answer a few questions:
   - your Instagram handle
   - your niche or business
   - the topic (or ask Claude to suggest some)
   - whether you have your own photos
   - whether Claude should research the facts, or you'll give them
   - how many slides (5, 6 or 7)
4. Pick a style by its number (see below), choose **free** or **paid**, and approve the plan.
5. Your carousel opens in your browser. Check the slides, then click **Download all**.

You can also give everything in one message:

```
/carousel-studio
Handle: @yourname
Niche: web development for beginners
Topic: 5 Git mistakes beginners make
Style: Notes App, free, 6 slides, research the facts yourself.
```

---

## The 12 styles

Every style, with 4 example slides each. The number is what you tell Claude when it asks which style.

![All 12 carousel styles, 4 slides each, numbered 1 to 12](carousel/style-references.jpg)

| # | style | looks like | best for |
|---|---|---|---|
| 1 | Midnight Bioluminescent | a dark meadow with a teal glow, frosted-glass cards | tech, AI, finance, data |
| 2 | Archival Swiss Poster | old poster paper, a red block, one huge word, an archive photo | history, design, news |
| 3 | Chalk-on-Ground | chalk lettering written on a lawn | creators, coaches, motivation |
| 4 | Papercut Collage | torn paper, tape, black-and-white cutouts | explainers, education |
| 5 | Scrapbook Diary | paper or your photos, handwriting, doodles, taped prints | creators, lifestyle, tips |
| 6 | Halftone Cutout | dotted cutouts, newspaper scraps, neon colours | tech, media, marketing |
| 7 | Editorial Magazine | a clean magazine page with a big serif headline | brand stories, opinion, culture |
| 8 | Story Path | numbered parts with one line running across all slides | founder stories, case studies |
| 9 | Notes App | looks like a note on your phone, with a checklist | tips, checklists |
| 10 | Microblog | one short text post per slide, with your name and avatar | opinions, threads |
| 11 | Photo Dump | your own photos, full-size or as tilted prints | travel, events, recaps |
| 12 | Bold Colours + Big Numbers | a loud colour on each slide and a huge number | listicles, how-tos, stats |

**Using your own photos?** Claude also has 5 layouts made for them and picks the best one for each photo.

You can also open the clickable gallery, **STYLES.html** in the `carousel` folder.

---

## Other kinds of carousel

| type this | what you get |
|---|---|
| **`/seamless-carousel`** | one long picture cut into 5 slides, so your photos and little props flow from one slide into the next when people swipe |
| **`/engaging-carousel`** | 5 video slides that tell a story out loud, with a voice and your music (needs a one-time setup) |
| **`/zero-dollar-carousel`** | sets things up so you can make carousels with a free AI model, without a Claude subscription |

---

## Add your own style

Type **`/add-carousel-style`** when you want a new look in the gallery. Claude asks you for:

- an example of the look: an image, a Pinterest, Behance or Instagram link, or a description
- a name for it
- what kind of topics it suits
- where its pictures should come from
- anything it must have, like your brand colours

Claude builds it and shows you sample slides. It's only added to the gallery, and to the picture above,
once you say it looks right.

---

## Free or paid

- **Free** costs nothing. Pictures come from your own photos, free-to-use photo sites (credited on the
  slide), or are drawn by the computer.
- **Paid** has AI paint the pictures with **the image AI you already use**: Google Gemini (Nano Banana),
  OpenAI (ChatGPT's GPT Image), Replicate, fal.ai, kie.ai, any service with an OpenAI-style API, or the
  Higgsfield connector. Rename `.env.example` to `.env` and paste the key of the one you have (just one).
  Claude tells you the cost first and never spends anything until you say "go".

When it needs pictures in free mode, Claude asks where to look first. If you pick Pinterest, keep in mind
that most pins belong to other people, so posting them can lead to a copyright claim.

---

## Where your carousels are

Finished slides are saved in the **`carousel/output`** folder, one folder per carousel. To look at past
carousels again in your browser, just ask Claude to "open the preview of all my carousels".

---

## Good to know

- Text and numbers are never part of an AI picture, so they never come out garbled.
- Claude fact-checks every number and credits every photo and screenshot it uses.
- Your own photos stay on your computer and are never sent to a paid AI unless you ask.
- The first time on a new computer, Claude installs what it needs. This takes a few minutes, once.
- You need an internet connection while making slides: the fonts load from Google Fonts, and free
  photos and logos are downloaded as needed. Without internet, text falls back to plain system fonts.
- On Windows a few things differ slightly from a Mac: cut-out edges around people (especially hair)
  can be a little rougher, and emoji and some fonts look like Windows' own. The talking carousel
  works on Windows too; its one-time setup runs in Git Bash (comes with Git for Windows) and needs
  Node 22+ and ffmpeg.
