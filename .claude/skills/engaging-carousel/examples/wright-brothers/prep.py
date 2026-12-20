"""prep.py — every real picture and clip for the Wright brothers carousel, treated ONCE (one treated file per raw
picture, named like the raw, so no picture can show up in two beats). Run from the project folder with the skill env:
  <skill>/scripts/py prep.py
"""
import os, sys, subprocess
SK = os.environ.get('EC_SKILL', '__EC_SKILL__')       # new_carousel.py fills in where the skill is installed
sys.path.insert(0, os.path.join(SK, 'scripts'))
from treat import treat

R, U, C = 'media/raw', 'media/use', 'media/clips'
os.makedirs(U, exist_ok=True); os.makedirs(C, exist_ok=True)
FULL, CARD = (1188, 1485), (600, 750)

# full-frame stills: name (= raw file name): (look, focus, halftone, vignette)
STILLS = {
    'flyer_side':      ('mono', (0.5, 0.5), 0.0, 0.7),    # 01 "The first airplane" (the cover)
    'orville_shop':    ('warm', (0.45, 0.4), 0.0, 0.66),  # 01 "bicycle mechanics." (Orville at work in the shop)
    'shop_bw':         ('mono', (0.42, 0.5), 0.0, 0.62),  # 01 "Just a shop in Ohio."
    'wilbur':          ('mono', (0.5, 0.35), 0.0, 0.65),  # 02 "Wilbur"
    'orville':         ('mono', (0.5, 0.35), 0.0, 0.65),  # 02 "and Orville Wright"
    'bicycle':         ('warm', (0.5, 0.55), 0.0, 0.68),  # 02 "opened a bicycle shop" (their own St. Clair bicycle)
    'shop_today':      ('natural', (0.45, 0.5), 0.0, 0.66),  # 02 "in Dayton."
    'flyer_1904':      ('warm', (0.55, 0.5), 0.0, 0.68),  # 02 "Its profits paid"
    'flyer_circling':  ('teal', (0.45, 0.45), 0.2, 0.7),  # 02 "for flight." + tail (small original: halftone)
    'glider_kite':     ('teal', (0.55, 0.32), 0.0, 0.7),  # 03 "Their 1901 glider" (flown as a kite)
    'glider_landing':  ('mono', (0.5, 0.55), 0.0, 0.66),  # 03 "lifted a third"
    'tunnel_replica':  ('natural', (0.3, 0.5), 0.0, 0.68),  # 03 "So they built a wind tunnel."
    'first_flight':    ('natural', (0.42, 0.45), 0.0, 0.66),  # 04 "Orville flew for twelve seconds."
    'kill_devil':      ('mono', (0.5, 0.5), 0.25, 0.68),  # 04 "One hundred and twenty feet." (small original: halftone)
    'kitty_sat':       ('teal', (0.62, 0.35), 0.0, 0.7), # 05 "That same day," (Kitty Hawk and Kill Devil Hills)
    'flyer2_brothers': ('warm', (0.3, 0.5), 0.0, 0.68),  # 05 "Wilbur flew fifty-nine seconds."
    'bicycle_front':   ('mono', (0.5, 0.45), 0.0, 0.66),  # 05 "All from a bicycle shop."
    'monument':        ('mono', (0.5, 0.4), 0.0, 0.6),   # 05 end card
}
# paper cards and pages, kept whole (no crop to the slide)
PAPERS = {'brothers_oval': (760, 668), 'diary': (640, 661), 'paper_1903': (900, 847)}

for name, (lk, focus, ht, vig) in STILLS.items():
    src = next(f'{R}/{f}' for f in os.listdir(R) if os.path.splitext(f)[0] == name)
    treat(src, f'{U}/{name}.jpg', lk, FULL, focus, None, ht, vig)
for name, size in PAPERS.items():
    src = next(f'{R}/{f}' for f in os.listdir(R) if os.path.splitext(f)[0] == name)
    treat(src, f'{U}/{name}.jpg', 'natural', size, (0.5, 0.5), None, 0.0, None)

# moving footage: 1080x1350, 30 fps CFR, graded
CLIPS = {'wheel': ('v_wheel.mp4', 1.0, 1.8, 'warm', (0.6, 0.5)),     # 02 "In eighteen ninety-two,"
         'clouds': ('v_clouds.mp4', 1.0, 2.0, 'cold', (0.5, 0.5))}   # 03 tail: wind
for name, (raw, ss, dur, lk, focus) in CLIPS.items():
    subprocess.run([sys.executable, os.path.join(SK, 'scripts', 'clip.py'), f'{R}/{raw}', f'{C}/{name}.mp4', '--ss', str(ss),
                    '--dur', str(dur), '--look', lk, '--focus', f'{focus[0]},{focus[1]}'], check=True)
print('prep done:', len(os.listdir(U)), 'stills,', len(os.listdir(C)), 'clips')
