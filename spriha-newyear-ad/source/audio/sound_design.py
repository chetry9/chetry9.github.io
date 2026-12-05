"""Original music score + sound effects for the Spriha New Year 2027 / Class 8 reel.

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
OFF = 0.2
c = lambda x: x + OFF
DUR = 32.19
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
T_BUILD, T_MAIN, T_LOGO, T_END = c(3.9), c(6.4), c(22.4), 30.2
t = 0.0
while t < T_END - 1e-6:
    k = chord_at(t + .01); ch = PROG[k]
    sec = 'intro' if t < T_BUILD else 'build' if t < T_MAIN else 'main' if t < T_LOGO else 'final'
    pad([m + 12 for m in ch] + ([ch[0] + 24] if sec == 'final' else []), t, BAR + .5, .15, .3)
    if sec != 'intro':
        bass(ROOT[k], t, BAR * .48, .16); bass(ROOT[k], t + 1.0, BAR * .45, .13)
        arp = [0, 1, 2, 1, 2, 1, 0, 2]
        for i in range(8):
            tb = t + i * BEAT / 2
            if tb < T_END - .2: pluck(ch[arp[i]] + 24, tb, .07 if i % 2 == 0 else .045, (-1) ** i * .4)
        keys(ch[2] + 12, t, .07, -.15)
    else:
        keys(ch[2] + 12, t + .02, .10, -.2); keys(ch[0] + 12, t + 1.0, .07, .2)
    for b in range(4):
        tb = t + b * BEAT
        if tb >= T_END - .3: break
        if sec in ('main', 'final') or (sec == 'build' and b % 2 == 0): kick(tb, .42)
        if sec in ('main', 'final'):
            if b in (1, 3): clap(tb, .2)
            hat(tb + BEAT / 2, .09)
        # festive sleigh-style shaker on 16ths in the final section
        if sec == 'final':
            hat(tb + BEAT / 4, .04, -.4); hat(tb + 3 * BEAT / 4, .04, -.4)
    t += BAR

# countdown riser into the 2027 reveal
x = tt(2.0); n = rng.standard_normal(len(x))
sweep = np.zeros_like(n)
for j in range(16):
    a, b = j * len(n) // 16, (j + 1) * len(n) // 16
    sweep[a:b] = fft_lp(n[a:b], 400 + 9000 * (j / 16) ** 2)
place(mus, sweep * (x / 2.0) ** 2 * .35, c(3.85) - 2.0, 1.0)
# final resolution
pad([62, 66, 69, 74, 78], T_END, DUR - T_END, .2, .3)
for m, d in [(62, 0), (66, .04), (69, .08), (74, .12), (78, .16)]:
    keys(m + 12, T_END + d, .12, (d - .08) * 4, d=1.9)
bass(38, T_END, 1.8, .22); kick(T_END, .5)
mus[-int(1.0 * SR):] *= np.linspace(1, 0, int(1.0 * SR))[:, None]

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



def tick(g=1.0):
    x = tt(.04); return fft_hp(rng.standard_normal(len(x)), 3000) * np.exp(-x * 160) * g


def rocket(d=.55):
    x = tt(d); f = 900 + 1600 * (x / d)
    w = np.sin(2 * np.pi * np.cumsum(f) / SR) * .25 + fft_hp(rng.standard_normal(len(x)), 2500) * .3
    return w * (x / d) * env(len(x), .02, .05)


def crackle(d=1.6):
    s = np.zeros(int(SR * d))
    boom = impact(.5, .9)
    s[:len(boom)] += boom[:len(s)]
    for i in range(70):
        p = pop(2500 + rng.random() * 4500, .35); st = int((.15 + rng.random() * (d - .4)) * SR)
        s[st:st + len(p)] += p[:len(s) - st] * (1 - st / len(s))
    return s


FW = [3.95, 4.2, 4.45, 4.8, 5.1, 5.45, 5.75, 6.1, 21.55, 21.7, 21.9, 22.75, 23.2, 24.6, 26.2, 27.8, 29.3, 30.6]
PAN = [-.5, .5, 0, -.7, .7, -.4, .4, 0, -.5, .5, 0, -.6, .6, -.7, .7, -.5, .5, 0]
# clock ticks while the hands sweep to 12
for k in range(14):
    place(sfx, tick(.8), .25 + k * .26, .22, .1)
place(sfx, bell(587, 2.5, .8), c(3.6), .3); place(sfx, bell(880, 2.5, .6), c(3.62), .2)
for i in range(3): place(sfx, pop(700 + i * 90, .6), .2 + i * .1, .2)
place(sfx, impact(.8, 1.8), c(3.85), .6); place(sfx, shimmer(.6, 1175), c(3.85), .3)
for i in range(4): place(sfx, pop(900 + i * 120, .5), c(3.75) + i * .07, .2, .4)
for ft, pn in zip(FW, PAN):
    g = .55 if ft < 7 or 21 < ft < 22.5 else .3      # quieter under the phone number
    place(sfx, rocket(), c(ft) - .55, .12 * g / .55, pn)
    place(sfx, crackle(), c(ft), .32 * g / .55, pn)
# planner
place(sfx, whoosh(.8, .5, 300, 4000), c(6.25), .4)
place(sfx, thock(120, .8), c(6.9), .35)
for tw in (6.7, 7.6, 8.2): place(sfx, whoosh(.5, .5, 2000, 9000), c(tw), .08)   # pen strokes
place(sfx, impact(.4, 1.0), c(9.5), .4); place(sfx, whoosh(.45, .5, 1500, 8000), c(10.0), .14)
place(sfx, whoosh(.5, .4, 800, 6000), c(11.3), .3)                                # page turn
place(sfx, pop(780, .8), c(11.7), .3)
for i, a in enumerate((13.3, 15.05, 16.8)):
    place(sfx, whoosh(.6, .5, 2000, 9000), c(a), .07)
    place(sfx, pop(1200 + i * 150, .9), c(a) + .58, .35, (-.3, 0, .3)[i])
    place(sfx, bell(1568 + i * 220, 1.2, .3), c(a) + .6, .12)
# calendar
place(sfx, whoosh(.8, .5, 300, 4500), c(18.3), .4)
place(sfx, thock(100, 1.0), c(18.95), .45)
place(sfx, whoosh(.6, .5, 1500, 7000), c(20.4), .12)
place(sfx, impact(.9, 1.4), c(21.5), .6)
# final card
place(sfx, whoosh(.9, .5, 300, 5000), c(22.3), .4)
place(sfx, bell(587, 3.0, .6), c(22.5), .25); place(sfx, bell(880, 3.0, .45), c(22.54), .18)
place(sfx, impact(.5, 1.2), c(22.95), .4)
place(sfx, pop(780, .9), c(23.6), .3)
place(sfx, whoosh(.5, .5, 1000, 6000), c(27.1), .12)
place(sfx, shimmer(.4, 1760), c(28.7), .16)
place(sfx, whoosh(.8, .5, 1500, 9000), c(27.3), .1)


def save(fn, x, peak=.89):
    x = x / max(1e-9, np.abs(x).max()) * peak
    w = wave.open(fn, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((x * 32767).astype('<i2').tobytes()); w.close()


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    save(f'{out}/music.wav', reverb(mus, 2.2, .25))
    save(f'{out}/sfx.wav', reverb(sfx, 1.4, .15))
    print('ok', DUR)
