"""Slide 05 — payoff + CTA. "That same day, Wilbur flew fifty-nine seconds. All from a bicycle shop. Follow for more origin stories."
Every time comes from the voice (data/05.words.json). Every picture appears once in the whole carousel."""
import os, sys
sys.path.insert(0, os.path.join(os.environ.get('EC_SKILL', os.path.expanduser('~/.claude/skills/engaging-carousel')), 'components'))
from ec_devices import *

V = Words('../../data/05.words.json')
U = 'media/use'
c = Comp(10.0)
T = {k: fr(V.t(w)) for k, w in dict(wilbur='Wilbur', fifty='fifty-nine', all_='All', follow='Follow').items()}

# 0.00 "That same day," — Kitty Hawk and Kill Devil Hills from space (teal)
still(c, 0, T['wilbur'], f'{U}/kitty_sat.jpg', z=1, push=1.07)
captions(c, [([('That', 0.0), ('same', V.t('same')), ('day,', V.t('day,'))], T['wilbur'], 'serif')])
finish(c, 0, T['wilbur'], grid=True)

# 1.34 "Wilbur flew fifty-nine seconds." — the brothers with their Flyer (amber); 59 seconds in chrome serif
still(c, T['wilbur'], T['all_'], f'{U}/flyer2_brothers.jpg', z=1, push=1.08)
tile_reveal(c, T['wilbur'], f'{U}/flyer2_brothers.jpg', z=2, seed=14)
keyword(c, T['fifty'], T['all_'], '59 seconds', z=40, y=560, kind='title', size=150)
captions(c, [(V.span('Wilbur', 'seconds.'), T['all_'])], y='80%')
finish(c, T['wilbur'], T['all_'], grid=False)

# 3.35 "All from a bicycle shop." — the callback: their own bicycle, head on (B&W)
still(c, T['all_'], T['follow'], f'{U}/bicycle_front.jpg', z=1, push=1.08)
tile_reveal(c, T['all_'], f'{U}/bicycle_front.jpg', z=2, seed=16)
captions(c, [(V.span('All', 'shop.'), T['follow'], 'serif')], y='76%')
finish(c, T['all_'], T['follow'], grid=False)

# 5.44 "Follow for more origin stories." — the end card over the Wright Brothers monument (B&W, dim), two bars assemble
_, mon = still(c, T['follow'], 10.0, f'{U}/monument.jpg', z=1, push=1.05)
c.pre.append(f'gsap.set("#{mon}",{{filter:"brightness(.42)"}});')
sfx(c, T['follow'], 'click')
captions(c, [(V.span('Follow', 'stories.'), 10.0, 'big')], y='48%')
ta = fr(V.e('stories.') + 0.15)
bl, br = c.uid('bar'), c.uid('bar')
c.clip(T['follow'], 10.0, f'<div id="{bl}" style="position:absolute;left:290px;top:900px;width:240px;height:10px;background:#fff"></div>'
                          f'<div id="{br}" style="position:absolute;left:550px;top:900px;width:240px;height:10px;background:var(--me-red)"></div>',
       z=50, cls='', style=f'position:absolute;left:0;top:0;width:{W}px;height:{H}px')
c.pre.append(f'gsap.set("#{bl}",{{x:-700}});gsap.set("#{br}",{{x:700}});')
c.at(f'tl.fromTo("#{bl}",{{x:-700}},{{x:0,duration:0.28,ease:"power3.out",immediateRender:false}},{ta:.4f});')
c.at(f'tl.fromTo("#{br}",{{x:700}},{{x:0,duration:0.28,ease:"power3.out",immediateRender:false}},{ta + 0.06:.4f});')
finish(c, T['follow'], 10.0, grid=False)

c.write('index.html', title='05 payoff')
c.write_cues('cues.json')
print('05 built', len(c.cues), 'cues')
