"""Slide 04 — breakthrough. "December seventeenth, nineteen oh three. Orville flew for twelve seconds. One hundred and twenty feet."
Every time comes from the voice (data/04.words.json). Every picture appears once in the whole carousel."""
import os, sys
sys.path.insert(0, os.path.join(os.environ.get('EC_SKILL', os.path.expanduser('~/.claude/skills/engaging-carousel')), 'components'))
from ec_devices import *

V = Words('../../data/04.words.json')
U = 'media/use'
c = Comp(10.0)
T = {k: fr(V.t(w)) for k, w in dict(orville='Orville', twelve='twelve', one='One', twenty='twenty').items()}
TAIL = 8.20

# 0.00 "December seventeenth, nineteen oh three." — Orville's own diary for that day, the date in ink above and below
paper_card(c, 0, T['orville'], f'{U}/diary.jpg', z=1, card_w=620, above=V.span('December', 'seventeenth,'),
           below=V.span('nineteen', 'three.'), invert_in=0)

# 2.86 "Orville flew for twelve seconds." — the photograph of the first flight; the seconds count up on "twelve"
still(c, T['orville'], T['one'], f'{U}/first_flight.jpg', z=1, push=1.08)
sfx(c, T['orville'], 'click')
count_up(c, T['twelve'], T['one'], 0, 12, z=40, t_run=T['twelve'], run=0.5, fmt='{}', y=520, size=240, tick_every=1000)
captions(c, [(V.span('Orville', 'seconds.'), T['one'])], y='80%')
finish(c, T['orville'], T['one'], grid=True)

# 4.80 "One hundred and twenty feet." — the Flyer at the foot of Big Kill Devil Hill (B&W, halftone); 120 feet in chrome serif
still(c, T['one'], TAIL, f'{U}/kill_devil.jpg', z=1, push=1.07)
tile_reveal(c, T['one'], f'{U}/kill_devil.jpg', z=2, seed=8)
keyword(c, T['twenty'], TAIL, '120 feet', z=40, y=560, kind='title', size=170)
captions(c, [(V.span('One', 'feet.'), TAIL, 'serif')], y='78%')
finish(c, T['one'], TAIL, grid=False)

# tail — the news, eleven days later: "MACHINE THAT FLIES" (The Newark Advocate, 28 December 1903)
focus_card(c, TAIL, 10.0, f'{U}/paper_1903.jpg', z=1, card_w=900, y=620)
swipe_cue(c, 9.05, 10.0)

c.write('index.html', title='04 breakthrough')
c.write_cues('cues.json')
print('04 built', len(c.cues), 'cues')
