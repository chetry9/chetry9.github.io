"""Original music score + sound effects for the Spriha Class 8 ad.

Everything here is synthesised from scratch (no samples), so the music is
original and needs no licence. Outputs (48 kHz stereo WAV):
  music.wav  - uplifting corporate bed, 120 BPM, D major, I-V-vi-IV
  sfx.wav    - whooshes, block placements, impacts, logo accent, pops
Cue times are VO-time + OFF, matching index.html.
Usage: python3 sound_design.py <out_dir>
"""
import sys, wave
import numpy as np

SR = 48000
OFF = 0.4
c = lambda x: x + OFF
DUR = 42.62
N = int(SR * DUR)
rng = np.random.default_rng(7)


def tt(d):
    return np.arange(int(SR * d)) / SR


def nf(m):
    return 440 * 2 ** ((m - 69) / 12)


def env(n, a, r):
    e = np.ones(n)
    A, R = int(a * SR), int(r * SR)
    if A: e[:A] = np.linspace(0, 1, A)
    if R: e[-R:] *= np.linspace(1, 0, R)
    return e


def place(buf, sig, t, g=1.0, pan=0.0):
    i = int(t * SR)
    if i >= len(buf): return
    sig = sig[: len(buf) - i]
    l, r = np.sqrt((1 - pan) / 2), np.sqrt((1 + pan) / 2)
    buf[i:i + len(sig), 0] += sig * g * l
    buf[i:i + len(sig), 1] += sig * g * r


def onepole(x, a):
    # vectorised-enough one-pole lowpass via cumulative filtering in blocks
    y = np.empty_like(x); s = 0.0
    for i in range(len(x)):
        s += a * (x[i] - s); y[i] = s
    return y


def fft_lp(x, cutoff):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / np.sqrt(1 + (f / cutoff) ** 4)
    return np.fft.irfft(X, len(x))


def fft_hp(x, cutoff):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / np.sqrt(1 + (cutoff / np.maximum(f, 1)) ** 4)
    return np.fft.irfft(X, len(x))


def reverb(st, decay=1.9, mix=0.22):
    n = int(SR * decay)
    out = np.zeros((len(st) + n, 2))
    for ch in range(2):
        ir = rng.standard_normal(n) * np.exp(-np.arange(n) / SR * 6.9 / decay)
        ir = fft_lp(ir, 5200); ir[: int(.012 * SR)] *= np.linspace(0, 1, int(.012 * SR))
        ir /= np.sqrt((ir ** 2).sum())
        L = 1 << int(np.ceil(np.log2(len(st) + n)))
        wet = np.fft.irfft(np.fft.rfft(st[:, ch], L) * np.fft.rfft(ir, L), L)[: len(st) + n]
        out[:, ch] = wet * mix
        out[: len(st), ch] += st[:, ch]
    return out[: len(st)]


# ------------------------------------------------------------------ MUSIC
mus = np.zeros((N, 2))
BEAT = 0.5          # 120 BPM
BAR = 2.0
# D  A  Bm  G   (I V vi IV)
PROG = [[62, 66, 69], [57, 61, 64], [59, 62, 66], [55, 59, 62]]
ROOT = [50, 45, 47, 43]


def pad(notes, t0, d, g, bright=0.25):
    x = tt(d); s = np.zeros_like(x)
    for m in notes:
        for det in (-0.08, 0.0, 0.08):
            f = nf(m + det)
            s += np.sin(2 * np.pi * f * x) + bright * np.sin(4 * np.pi * f * x) + bright * .4 * np.sin(6 * np.pi * f * x)
    s *= env(len(x), min(.7, d / 3), min(.9, d / 3)) / (len(notes) * 3)
    place(mus, s, t0, g, -.3); place(mus, s, t0 + .011, g, .3)


def keys(m, t0, g, pan=0.0, d=1.6):
    x = tt(d); f = nf(m)
    s = (np.sin(2 * np.pi * f * x) * np.exp(-x * 2.2)
         + .45 * np.sin(2 * np.pi * 2.003 * f * x) * np.exp(-x * 4)
         + .18 * np.sin(2 * np.pi * 3.01 * f * x) * np.exp(-x * 7)
         + .08 * np.sin(2 * np.pi * 4.2 * f * x) * np.exp(-x * 12))
    s *= env(len(x), .004, .2)
    place(mus, s, t0, g, pan)


def pluck(m, t0, g, pan=0.0):
    x = tt(.45); f = nf(m)
    s = (np.sin(2 * np.pi * f * x) + .5 * np.sin(4 * np.pi * f * x) * np.exp(-x * 10)) * np.exp(-x * 9)
    s *= env(len(x), .003, .05)
    place(mus, s, t0, g, pan)


def bass(m, t0, d, g):
    x = tt(d); f = nf(m)
    s = np.tanh(1.6 * (np.sin(2 * np.pi * f * x) + .3 * np.sin(4 * np.pi * f * x))) * env(len(x), .015, .12)
    place(mus, s, t0, g)


def kick(t0, g):
    x = tt(.4); f = 48 + 110 * np.exp(-x * 28)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 7.5)
    s[:int(.003 * SR)] += rng.standard_normal(int(.003 * SR)) * .3
    place(mus, s, t0, g)


def clap(t0, g):
    x = tt(.25); n = fft_hp(rng.standard_normal(len(x)), 900)
    e = np.exp(-x * 26) + .6 * np.exp(-np.maximum(x - .012, 0) * 30) * (x > .012)
    place(mus, n * e * .5, t0, g, .1)


def hat(t0, g, pan=.35):
    x = tt(.07); n = fft_hp(rng.standard_normal(len(x)), 7000)
    place(mus, n * np.exp(-x * 70), t0, g, pan)


def chord_at(t):
    return int(((t - c(0.0)) // BAR) % 4)


# section map (video time)
T_BUILD, T_MAIN, T_LIFT, T_LOGO, T_FINAL, T_END = c(5.0), c(11.0), c(22.6), c(27.6), c(29.6), 40.4
t = 0.0
while t < T_END - 1e-6:
    k = chord_at(t + .01); ch = PROG[k]
    sec = ('intro' if t < T_BUILD else 'build' if t < T_MAIN else 'main' if t < T_LIFT else
           'lift' if t < T_LOGO else 'logo' if t < T_FINAL else 'final')
    pad([m + 12 for m in ch] + ([ch[0] + 24] if sec in ('lift', 'final') else []), t, BAR + .5,
        .16 if sec in ('intro', 'logo') else .13, .35 if sec in ('lift', 'final') else .22)
    if sec != 'intro':
        bass(ROOT[k], t, BAR * .48, .16); bass(ROOT[k], t + 1.0, BAR * .45, .13)
    # keys melody line (simple, hopeful)
    if sec in ('intro', 'logo'):
        keys(ch[2] + 12, t + .02, .10, -.2); keys(ch[0] + 12, t + 1.0, .07, .2)
    else:
        arp = [0, 1, 2, 1, 2, 1, 0, 2]
        for i in range(8):
            tb = t + i * BEAT / 2
            if tb < T_END - .2:
                pluck(ch[arp[i]] + 24, tb, .07 if i % 2 == 0 else .045, (-1) ** i * .4)
        if sec in ('main', 'final', 'lift'):
            keys(ch[2] + 12, t, .07, -.15)
    for b in range(4):
        tb = t + b * BEAT
        if tb >= T_END - .3: break
        if sec in ('main', 'final') or (sec == 'build' and tb > c(7.0)):
            kick(tb, .42)
        if sec in ('main', 'final'):
            if b in (1, 3): clap(tb, .2)
            hat(tb + BEAT / 2, .09)
        if sec == 'lift' and tb < c(26.0):
            hat(tb + BEAT / 2, .06)
    t += BAR

# riser into the brand reveal
x = tt(1.6); n = rng.standard_normal(len(x))
sweep = np.zeros_like(n)
for j in range(16):                      # piecewise brightening noise
    a, b = j * len(n) // 16, (j + 1) * len(n) // 16
    sweep[a:b] = fft_lp(n[a:b], 400 + 9000 * (j / 16) ** 2)
place(mus, sweep * (x / 1.6) ** 2 * .35, T_LOGO - 1.6, 1.0)
# final resolution: big D chord + low octave, ring out
pad([62, 66, 69, 74, 78], T_END, DUR - T_END, .2, .3)
for m, d in [(62, 0), (66, .04), (69, .08), (74, .12), (78, .16)]:
    keys(m + 12, T_END + d, .12, (d - .08) * 4, d=2.2)
bass(38, T_END, 2.0, .22); kick(T_END, .5)
mus[-int(1.2 * SR):] *= np.linspace(1, 0, int(1.2 * SR))[:, None]

# ------------------------------------------------------------------ SFX
sfx = np.zeros((N, 2))


def whoosh(d=.5, peak=.5, lo=300, hi=5000, g=1.0):
    x = tt(d); n = rng.standard_normal(len(x)); out = np.zeros_like(n)
    seg = 24
    for j in range(seg):
        a, b = j * len(n) // seg, (j + 1) * len(n) // seg
        p = j / seg; cut = lo + (hi - lo) * np.exp(-((p - peak) / .25) ** 2)
        out[a:b] = fft_lp(n[a:b], cut)
    e = np.sin(np.pi * np.clip(x / d, 0, 1)) ** 2
    return out * e * 1.6 * g


def thock(f=140, g=1.0):        # block placement
    x = tt(.35)
    body = np.sin(2 * np.pi * np.cumsum(f * (1 + .6 * np.exp(-x * 40))) / SR) * np.exp(-x * 13)
    click = fft_lp(rng.standard_normal(len(x)), 2500) * np.exp(-x * 90) * .6
    return (body + click) * g


def impact(g=1.0, d=1.2):
    x = tt(d); f = 42 + 70 * np.exp(-x * 18)
    boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 4)
    air = fft_lp(rng.standard_normal(len(x)), 1800) * np.exp(-x * 9) * .5
    return (boom + air) * g


def pop(f=900, g=1.0):
    x = tt(.11); fr = f * (1 + 1.5 * np.exp(-x * 60))
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-x * 38) * g


def bell(f, d=2.0, g=1.0):
    x = tt(d)
    s = (np.sin(2 * np.pi * f * x) + .5 * np.sin(2 * np.pi * f * 2.76 * x) * np.exp(-x * 2)
         + .25 * np.sin(2 * np.pi * f * 5.4 * x) * np.exp(-x * 4)) * np.exp(-x * 2.2)
    return s * env(len(x), .002, .3) * g


def shimmer(g=1.0, base=1175):
    s = np.zeros(int(SR * 2.4))
    for i, m in enumerate([0, 4, 7, 12, 16, 19]):
        b = bell(base * 2 ** (m / 12), 1.8, .35); st = int(i * .06 * SR)
        s[st:st + len(b)] += b[: len(s) - st]
    return s * g


def ring(g=1.0):
    x = tt(.7); gate = (np.sin(2 * np.pi * 18 * x) > 0).astype(float)
    return (np.sin(2 * np.pi * 1250 * x) + np.sin(2 * np.pi * 1650 * x)) * .5 * fft_lp(gate, 600) * env(len(x), .01, .1) * g


# Scene 01
place(sfx, impact(.5, 2.0), 0.02, .55)
place(sfx, whoosh(1.4, .7, 200, 2400), 0.0, .35)
for k in range(6):
    place(sfx, thock(90 + k * 6, .5), .55 + k * .12, .35, -.3 + k * .12)
for i in range(3):
    place(sfx, pop(700 + i * 90, .6), .38 + i * .08, .3, -.2)
place(sfx, whoosh(.8, .55, 400, 6000), 1.0, .3, .2)
for i in range(4):
    place(sfx, pop(950 + i * 110, .6), 1.58 + i * .09, .28, .2)
place(sfx, shimmer(.6, 1175), 1.75, .32)
place(sfx, whoosh(.4, .5, 600, 7000), 0.12, .12)
place(sfx, whoosh(.4, .5, 600, 7000), c(2.55), .14)
place(sfx, whoosh(.75, .6, 300, 6500), c(4.75), .5)
# Scene 02 - blocks
place(sfx, whoosh(.9, .4, 300, 4000), c(4.95), .3)
for i, tl in enumerate([7.15, 7.7, 8.25, 8.8, 9.35]):
    place(sfx, whoosh(.35, .8, 500, 5000), c(tl) - .35, .12, (-.4, 0, .4, -.2, .2)[i])
    place(sfx, thock(150 - i * 8, 1.0), c(tl), .55 if i < 4 else .75, (-.4, 0, .4, -.2, .2)[i])
place(sfx, impact(.6, 1.4), c(9.35), .5)
place(sfx, pop(880, .8), c(9.72), .35)
# wipes
for tw in (10.55, 16.2, 19.4):
    place(sfx, whoosh(.7, .5, 400, 7000), c(tw), .45)
    place(sfx, thock(110, .5), c(tw) + .35, .25)
# Advantage 01
place(sfx, pop(760, .8), c(11.3), .35)
for i in range(20):
    r, q = divmod(i, 5)
    place(sfx, pop(1100 + (r + q) * 70, .5), c(11.45) + (r + q) * .09, .14, (q - 2) * .25)
place(sfx, shimmer(.5, 1568), c(13.0), .22)
for i in range(20):
    place(sfx, pop(1500 + i * 25, .25), c(14.85) + i * .03, .12)
place(sfx, impact(.45, 1.0), c(15.35), .45)
# Advantage 02
place(sfx, whoosh(.6, .7, 300, 5000), c(16.5), .35)
place(sfx, impact(.35, .9), c(17.05), .4)
place(sfx, pop(820, .8), c(16.85), .3, -.5); place(sfx, pop(980, .8), c(17.45), .3, .5)
place(sfx, whoosh(.5, .5, 600, 6000), c(17.2), .15, .4)
# Advantage 03
place(sfx, whoosh(.6, .7, 300, 4500), c(19.75), .35)
for i in range(6):
    place(sfx, pop(1300 + i * 60, .5), c(20.3) + i * .16 + .25, .14, .3)
place(sfx, bell(1568, 2.0, .6), c(21.65), .3); place(sfx, bell(2349, 1.6, .4), c(21.72), .22)
# Scene 04 - pathway
place(sfx, whoosh(.9, .5, 200, 3000), c(22.55), .35)
x = tt(4.4); n = rng.standard_normal(len(x)); tex = np.zeros_like(n)
for j in range(20):
    a, b = j * len(n) // 20, (j + 1) * len(n) // 20
    tex[a:b] = fft_lp(n[a:b], 300 + 3500 * j / 20)
place(sfx, tex * np.sin(np.pi * x / 4.4) * .35, c(23.0), 1.0)
for i in range(11):
    place(sfx, pop(700 + i * 55, .4), c(23.0) + 4.3 * ((i + 1) / 12) ** .9, .12, (-.3, .3)[i % 2])
# Scene 05 - brand reveal
place(sfx, shimmer(.6, 1175), c(27.2), .3)
place(sfx, impact(.6, 1.6), c(27.78), .55)
place(sfx, bell(587, 3.0, .7), c(28.0), .35); place(sfx, bell(880, 3.0, .5), c(28.04), .25)
place(sfx, bell(1175, 3.0, .4), c(28.08), .2)
# Scene 06 - admission
place(sfx, whoosh(.9, .5, 300, 5000), c(29.5), .4)
place(sfx, impact(.55, 1.2), c(29.9), .45)
place(sfx, whoosh(.45, .6, 800, 8000), c(31.05), .2)
place(sfx, pop(900, .8), c(32.15), .3)
place(sfx, impact(.8, 1.4), c(34.45), .55); place(sfx, shimmer(.5, 1568), c(34.45), .2)
place(sfx, pop(780, .9), c(35.9), .35)
place(sfx, ring(.6), c(36.5), .12); place(sfx, ring(.6), c(38.7), .09)
place(sfx, pop(1000, .6), c(36.65), .22)
place(sfx, shimmer(.4, 1760), c(37.3), .18)
place(sfx, whoosh(.8, .5, 1500, 9000), c(38.55), .12)


def save(fn, x, peak=.89):
    x = x / max(1e-9, np.abs(x).max()) * peak
    w = wave.open(fn, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((x * 32767).astype('<i2').tobytes()); w.close()


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    save(f'{out}/music.wav', reverb(mus, 2.2, .25))
    save(f'{out}/sfx.wav', reverb(sfx, 1.4, .15))
    print('ok', DUR)
