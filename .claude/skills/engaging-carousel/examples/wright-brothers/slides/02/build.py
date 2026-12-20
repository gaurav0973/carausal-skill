"""Slide 02 — origin. "In eighteen ninety-two, Wilbur and Orville Wright opened a bicycle shop in Dayton. Its profits paid for flight."
Every time comes from the voice (data/02.words.json). Every picture appears once in the whole carousel."""
import os, sys
sys.path.insert(0, os.path.join(os.environ.get('EC_SKILL', os.path.expanduser('~/.claude/skills/engaging-carousel')), 'components'))
from ec_devices import *

V = Words('../../data/02.words.json')
U, K = 'media/use', 'media/clips'
c = Comp(10.0)
T = {k: fr(V.t(w)) for k, w in dict(eighteen='eighteen', wilbur='Wilbur', orville='Orville', opened='opened', its='Its',
                                     flight='flight.').items()}
T['in2'] = fr(V.t('in', after=V.t('shop')))

# 0.00 "In eighteen ninety-two," — a bicycle wheel turning (moving, amber); 1892 in chrome serif on "eighteen"
broll(c, 0, T['wilbur'], f'{K}/wheel.mp4', z=1, rate=0.05)
keyword(c, 0, T['wilbur'], '1892', z=40, y=980, kind='title', size=190, blur_in=False)   # frame 0 reads
finish(c, 0, T['wilbur'], grid=True)

# 1.88 "Wilbur" — his portrait; 2.34 "and Orville Wright" — his
still(c, T['wilbur'], T['orville'], f'{U}/wilbur.jpg', z=1, push=1.06)
sfx(c, T['wilbur'], 'click')
still(c, T['orville'], T['opened'], f'{U}/orville.jpg', z=1, push=1.06)
sfx(c, T['orville'], 'click')
captions(c, [(V.span('Wilbur', 'Wright'), T['opened'], 'serif')], y='80%')
finish(c, T['wilbur'], T['opened'], grid=False)

# 3.06 "opened a bicycle shop" — one of the bicycles they built and sold, the St. Clair (amber)
still(c, T['opened'], T['in2'], f'{U}/bicycle.jpg', z=1, push=1.08)
tile_reveal(c, T['opened'], f'{U}/bicycle.jpg', z=2, seed=7)
captions(c, [(V.span('opened', 'shop'), T['in2'])], y='80%')
finish(c, T['opened'], T['in2'], grid=False)

# 4.66 "in Dayton." — the Wright Cycle Company building in Dayton today
still(c, T['in2'], T['its'], f'{U}/shop_today.jpg', z=1, push=1.07)
sfx(c, T['in2'], 'click')
captions(c, [(V.span('in', 'Dayton.', after=V.t('shop')), T['its'])], y='80%')

# 5.52 "Its profits paid for" — what the shop paid for: the 1904 Flyer over Huffman Prairie, near Dayton
still(c, T['its'], T['flight'], f'{U}/flyer_1904.jpg', z=1, push=1.08)
sfx(c, T['its'], 'click')
captions(c, [(V.span('Its', 'for'), T['flight'])], y='80%')

# 6.72 "flight." — the Flyer circling (teal, halftone), the word big; tail
still(c, T['flight'], 10.0, f'{U}/flyer_circling.jpg', z=1, push=1.07)
tile_reveal(c, T['flight'], f'{U}/flyer_circling.jpg', z=2, seed=9)
captions(c, [([('flight.', V.t('flight.'))], 10.0, 'big')], y='70%')
finish(c, T['its'], 10.0, grid=False)
swipe_cue(c, 9.05, 10.0)

c.write('index.html', title='02 origin')
c.write_cues('cues.json')
print('02 built', len(c.cues), 'cues')
