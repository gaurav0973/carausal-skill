"""Slide 01 — hook. "The first airplane was built by two bicycle mechanics. No diplomas. No investors. Just a shop in Ohio."
Every time comes from the voice (data/01.words.json). Every picture appears once in the whole carousel."""
import os, sys
sys.path.insert(0, os.path.join(os.environ.get('EC_SKILL', os.path.expanduser('~/.claude/skills/engaging-carousel')), 'components'))
from ec_devices import *

V = Words('../../data/01.words.json')
U = 'media/use'
c = Comp(10.0)
T = {k: fr(V.t(w)) for k, w in dict(was='was', bicycle='bicycle', no1='No', just='Just').items()}
T['no2'] = fr(V.t('No', 2))

# 0.00 "The first airplane" — the cover: the 1903 Wright Flyer, side on (B&W), SOUND ON
still(c, 0, T['was'], f'{U}/flyer_side.jpg', z=1, push=1.06)
sound_on(c, 0, 3.0)
captions(c, [([('The', 0.0), ('first', V.t('first')), ('airplane', V.t('airplane'))], T['was'])], y='58%')
finish(c, 0, T['was'], grid=True)

# 0.98 "was built by two" — the two of them, as a 1903 newspaper printed them, the words in ink above
paper_card(c, T['was'], T['bicycle'], f'{U}/brothers_oval.jpg', z=1, card_w=760, above=V.span('was', 'two'))

# 2.02 "bicycle mechanics." — Orville at work in their shop, in his apron (amber)
still(c, T['bicycle'], T['no1'], f'{U}/orville_shop.jpg', z=1, push=1.08)
tile_reveal(c, T['bicycle'], f'{U}/orville_shop.jpg', z=2, seed=3)
captions(c, [(V.span('bicycle', 'mechanics.'), T['no1'], 'serif')], y='76%')
finish(c, T['bicycle'], T['no1'], grid=False)

# 3.74 "No diplomas. No investors." — black, the voice alone (the bed cuts out)
black(c, T['no1'], T['just'], z=1)
captions(c, [(V.span('No', 'diplomas.'), T['no2'], 'serif'), (V.span('No', 'investors.', n=2), T['just'], 'serif')])
c.bed(T['no1'] - 0.02, T['just'] - 0.04, -70, 0.012)

# 6.26 "Just a shop in Ohio." — the beat back; THE WRIGHT CYCLE CO., Dayton, tiled in
still(c, T['just'], 10.0, f'{U}/shop_bw.jpg', z=1, push=1.07)
tile_reveal(c, T['just'], f'{U}/shop_bw.jpg', z=2, seed=5)
captions(c, [(V.span('Just', 'Ohio.'), 10.0, 'serif')], y='72%')
finish(c, T['just'], 10.0, grid=True)
swipe_cue(c, 9.05, 10.0)

c.write('index.html', title='01 hook')
c.write_cues('cues.json')
print('01 built', len(c.cues), 'cues')
