"""The sound kit: one file per ROLE the devices cue, with its pre-roll and its level against the voice.

  scripts/py scripts/sfx_kit.py setup            download + prepare the open kit (once, ~1 MB)
  scripts/py scripts/sfx_kit.py show             print the roles, files, pre-rolls and levels

The kit lives in ~/.engaging-carousel/sfx/open/ with kit.json: {role: {file, preroll, peak_db, rel_db}}.
  preroll  seconds from the file's start to its transient (the mixer starts the file that much BEFORE
           the frame the device cued, plus 8 ms so the click lands just after the picture)
  peak_db  the file's loudest 20 ms RMS (dBFS)
  rel_db   where that peak sits against the narrator's speech level (median 50 ms RMS). The Maurya Edit
           mix: clicks only 2-7 dB under the voice, glitch and riser above it, sub tones felt more than heard.

open: Mixkit sound effects (Mixkit Sound Effects Free License: free for commercial use, no attribution;
  it does NOT allow redistributing the files, so this script downloads them on each machine instead of the
  skill shipping them). Read https://mixkit.co/license/#sfxFree before posting.
"""
import argparse, json, os, subprocess, sys
from pathlib import Path
import numpy as np

HOME = Path(os.environ.get('EC_HOME', Path.home() / '.engaging-carousel'))
SR = 48000
MIX = 'https://assets.mixkit.co/active_storage/sfx/{id}/{id}-preview.mp3'

# role: (mixkit id, transient: 'first' | 'peak' | 'end', keep seconds, rel_db vs voice)
OPEN = {
    'tick':       (1137, 'first', 0.09, -8.0),    # one pane / pop / strobe image: a train is one per frame
    'click':      (1137, 'first', 0.12, -5.0),    # a single pop or cut in a run
    'click_soft': (1119, 'first', 0.10, -9.0),    # a marker, a caption card, a swipe cue
    'swish':      (1486, 'peak', 0.60, -6.0),     # INTO a title: its transient is the cut
    'glitch':     (2946, 'first', 0.45, -3.0),    # over a 3-4 frame datamosh
    'riser':      (None, 'end', 1.30, 0.0),       # swells and peaks ON the cut (synthesised: no Mixkit file fits)
    'subtone':    (2615, 'first', 1.40, -12.0),   # under a black / UI card
    'subboom':    (2908, 'peak', 1.80, -6.0),     # a black card that needs weight
    'impact':     (2908, 'peak', 1.40, -2.0),     # the beat slamming back after a drop
    'hit':        (2152, 'peak', 1.20, -4.0),     # a single cut that needs weight (rare)
    'outro':      (2908, 'peak', 2.20, -4.0),     # the end ident / "link in bio"
}


def load(path):
    raw = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', str(path), '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


def save(path, y):
    path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s16le', str(path)],
                   input=y.astype(np.float32).tobytes(), check=True)


def env20(y):
    m = np.abs(y).max(1); h = SR // 50
    return np.array([np.sqrt(np.mean(m[i:i + h] ** 2) + 1e-12) for i in range(0, max(1, len(m) - h), SR // 1000)])  # 1 ms steps


def prepare(y, transient, keep):
    m = np.abs(y).max(1)
    if transient == 'first':                      # first sample above 30% of the file's peak
        t = int(np.argmax(m > 0.3 * m.max()))
    else:                                         # 'peak' / 'end': the loudest 20 ms
        t = int(np.argmax(env20(y)) * SR / 1000 + SR // 100)
    a = max(0, t - int(0.012 * SR)) if transient == 'first' else max(0, t - int(keep * SR * (0.85 if transient == 'peak' else 1)))
    b = min(len(y), a + int(keep * SR)) if transient == 'first' else min(len(y), t + int(keep * SR * 0.15) + int(0.25 * SR))
    seg = y[a:b].copy()
    f = min(len(seg) // 3, int(0.03 * SR))        # de-click the edges
    if f > 0:
        seg[-f:] *= np.linspace(1, 0, f)[:, None]
        if transient != 'first': seg[:int(0.004 * SR)] *= np.linspace(0, 1, int(0.004 * SR))[:, None]
    seg = seg / (np.abs(seg).max() + 1e-9) * 0.891           # peak -1 dBFS
    pre = (t - a) / SR
    pk = 20 * np.log10(env20(seg).max())
    return seg, round(pre, 4), round(float(pk), 2)


def synth_riser(dur=1.30, seed=7):
    """A noise swell that rises ~30 dB and sweeps up, ending hard on its last sample = the cut (a 20-33 dB
    rise peaking within 0.15 s of the cut). Deterministic."""
    n = int(dur * SR); t = np.arange(n) / SR
    rng = np.random.default_rng(seed); x = rng.standard_normal((n, 2)).astype(np.float32)
    X = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(n, 1 / SR)
    x = np.fft.irfft(X * (1 / (1 + (f / 5000) ** 2))[:, None], n, axis=0)          # darker noise
    out = np.zeros_like(x); seg = SR // 50                                          # a one-pole low-pass opening up
    for i in range(0, n, seg):
        fc = 300 * (40 ** (i / n)); a = np.exp(-2 * np.pi * fc / SR); y0 = out[i - 1] if i else np.zeros(2)
        for j in range(i, min(n, i + seg)):
            y0 = (1 - a) * x[j] + a * y0; out[j] = y0
    sub = np.sin(2 * np.pi * (40 * t + 30 * t ** 2 / dur))[:, None] * 0.5
    y = (out / (np.abs(out).max() + 1e-9) + sub) * (10 ** ((t / dur) ** 2.2 * 30 / 20) / 10 ** (30 / 20))[:, None]
    y[-int(0.004 * SR):] *= np.linspace(1, 0, int(0.004 * SR))[:, None]
    return (y / (np.abs(y).max() + 1e-9) * 0.891).astype(np.float32)


def setup_open():
    d = HOME / 'sfx/open'; d.mkdir(parents=True, exist_ok=True)
    cache = HOME / 'sfx/_mixkit'; cache.mkdir(parents=True, exist_ok=True)
    kit = {}
    for role, (mid, tr, keep, rel) in OPEN.items():
        if mid is None:
            seg = synth_riser(keep); pk = round(float(20 * np.log10(env20(seg).max())), 2)
            save(d / f'{role}.wav', seg)
            kit[role] = {'file': f'{role}.wav', 'preroll': round(keep - 0.004, 4), 'peak_db': pk, 'rel_db': rel, 'source': 'synthesised'}
            print(f'{role:11s} synthesised  pre-roll {keep * 1000:5.0f} ms  peak {pk:6.1f} dB  sits {rel:+.0f} dB vs voice'); continue
        src = cache / f'{mid}.mp3'
        if not src.exists():
            subprocess.run(['curl', '-sSL', '--max-time', '60', '-o', str(src), MIX.format(id=mid)], check=True)
        seg, pre, pk = prepare(load(src), tr, keep)
        save(d / f'{role}.wav', seg)
        kit[role] = {'file': f'{role}.wav', 'preroll': pre, 'peak_db': pk, 'rel_db': rel, 'source': f'Mixkit #{mid}'}
        print(f'{role:11s} mixkit {mid}  pre-roll {pre * 1000:5.0f} ms  peak {pk:6.1f} dB  sits {rel:+.0f} dB vs voice')
    (d / 'kit.json').write_text(json.dumps(kit, indent=1))
    (d / 'LICENSE.txt').write_text('Mixkit Sound Effects Free License: https://mixkit.co/license/#sfxFree\n'
                                   'Downloaded on this computer by sfx_kit.py. Do not redistribute these files on their own.\n')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('cmd', choices=['setup', 'show']); ap.add_argument('--kit', default='open', choices=['open'])
    a = ap.parse_args()
    if a.cmd == 'setup':
        setup_open()
    else:
        print(json.dumps(json.loads((HOME / 'sfx' / a.kit / 'kit.json').read_text()), indent=1))
