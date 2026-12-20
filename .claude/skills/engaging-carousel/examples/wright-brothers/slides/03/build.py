"""Slide 03 — struggle / turn. "Their nineteen oh one glider lifted a third of what the math promised. So they built a wind tunnel."
Every time comes from the voice (data/03.words.json). Every picture appears once in the whole carousel."""
import os, sys
sys.path.insert(0, os.path.join(os.environ.get('EC_SKILL', os.path.expanduser('~/.claude/skills/engaging-carousel')), 'components'))
from ec_devices import *

V = Words('../../data/03.words.json')
U, K = 'media/use', 'media/clips'
c = Comp(10.0)
T = {k: fr(V.t(w)) for k, w in dict(nineteen='nineteen', lifted='lifted', third='third', so='So').items()}
TAIL = 8.30

# 0.00 "Their 1901 glider" — the 1901 glider flown as a kite at Kitty Hawk (teal); "1901 glider" in chrome serif
still(c, 0, T['lifted'], f'{U}/glider_kite.jpg', z=1, push=1.07)
keyword(c, T['nineteen'], T['lifted'], '1901 glider', z=40, y=1000, kind='title', size=150)
captions(c, [([('Their', 0.0)], T['nineteen'])], y='74%')
finish(c, 0, T['lifted'], grid=True)

# 2.14 "lifted a third of what the math promised." — the glider landing hard on the sand (B&W); the one red word
still(c, T['lifted'], T['so'], f'{U}/glider_landing.jpg', z=1, push=1.08)
tile_reveal(c, T['lifted'], f'{U}/glider_landing.jpg', z=2, seed=4)
keyword(c, T['third'], T['so'], 'A third', z=40, y=560, kind='shock', blur_in=False)
captions(c, [(V.span('lifted', 'promised.'), T['so'])], y='80%')
finish(c, T['lifted'], T['so'], grid=False)

# 4.74 "So they built a wind tunnel." — a replica of their 1901 wind tunnel
still(c, T['so'], TAIL, f'{U}/tunnel_replica.jpg', z=1, push=1.07)
tile_reveal(c, T['so'], f'{U}/tunnel_replica.jpg', z=2, seed=6)
captions(c, [(V.span('So', 'tunnel.'), TAIL, 'serif')], y='74%')
finish(c, T['so'], TAIL, grid=True)

# tail — moving air: clouds driven by the wind (moving, cold)
broll(c, TAIL, 10.0, f'{K}/clouds.mp4', z=1, rate=0.05)
sfx(c, TAIL, 'click_soft')
finish(c, TAIL, 10.0, grid=False)
swipe_cue(c, 9.05, 10.0)

c.write('index.html', title='03 the turn')
c.write_cues('cues.json')
print('03 built', len(c.cues), 'cues')
