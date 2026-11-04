"""Synthesize the soundtrack: music and sound effects as one mix.

Usage: python music.py <out.wav>
Key: C major, 110 BPM. Chords per bar: Fmaj7, G6, Em7, Am7.
Sound-effect times match the storyboard in ../brag-plan.md.
"""
import sys
import numpy as np
from scipy.signal import fftconvolve, butter, sosfilt

SR = 48000
DUR = 21.5
BPM = 110.0
BEAT = 60.0 / BPM
N = int(SR * DUR)
rng = np.random.default_rng(7)

dry = np.zeros((N, 2))
send = np.zeros((N, 2))  # goes to the reverb


def midi(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def add(buf, sig, t, gain=1.0, pan=0.0):
    """Mix a mono signal into a stereo buffer at time t (s)."""
    i = int(t * SR)
    if i >= N:
        return
    sig = sig[: N - i]
    left = np.cos((pan + 1) * np.pi / 4)
    right = np.sin((pan + 1) * np.pi / 4)
    buf[i:i + len(sig), 0] += sig * gain * left
    buf[i:i + len(sig), 1] += sig * gain * right


def env(n, a, d, sustain=0.0, r=None):
    """Attack/decay envelope over n samples (times in seconds)."""
    t = np.arange(n) / SR
    e = np.where(t < a, t / max(a, 1e-4), sustain + (1 - sustain) * np.exp(-(t - a) / d))
    if r:
        e *= np.clip((n / SR - t) / r, 0, 1)
    return e


def lowpass(x, f, order=2):
    return sosfilt(butter(order, f, fs=SR, output="sos"), x)


def highpass(x, f, order=2):
    return sosfilt(butter(order, f, btype="high", fs=SR, output="sos"), x)


def bandpass(x, lo, hi):
    return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)


# ---------- Instruments ----------
def pad(notes, length):
    n = int(length * SR)
    t = np.arange(n) / SR
    s = np.zeros(n)
    for m in notes:
        for det in (-0.08, 0.0, 0.08):
            f = midi(m + det)
            s += np.sin(2 * np.pi * f * t) + 0.25 * np.sin(4 * np.pi * f * t + 0.3)
    s = lowpass(s, 1400)
    return s * env(n, 0.35, 9.0, 0.8, r=0.4) / (len(notes) * 3)


def pluck(m, length=0.6):
    n = int(length * SR)
    t = np.arange(n) / SR
    f = midi(m)
    s = np.sin(2 * np.pi * f * t) + 0.5 * np.sin(4 * np.pi * f * t) * np.exp(-t * 18) + 0.2 * np.sin(6 * np.pi * f * t) * np.exp(-t * 30)
    return s * env(n, 0.004, 0.16)


def bass(m, length):
    n = int(length * SR)
    t = np.arange(n) / SR
    f = midi(m)
    s = np.sin(2 * np.pi * f * t) + 0.3 * np.tanh(2.5 * np.sin(2 * np.pi * f * t))
    return lowpass(s, 500) * env(n, 0.01, 0.35, 0.55, r=0.06)


def kick():
    n = int(0.4 * SR)
    t = np.arange(n) / SR
    f = 48 + 110 * np.exp(-t * 32)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 9)


def shaker(length=0.06):
    n = int(length * SR)
    return highpass(rng.standard_normal(n), 7000) * env(n, 0.003, 0.018)


def clap():
    n = int(0.25 * SR)
    s = bandpass(rng.standard_normal(n), 900, 3000)
    e = np.zeros(n)
    for k, off in enumerate((0, 0.011, 0.022)):
        i = int(off * SR)
        e[i:] += np.exp(-np.arange(n - i) / SR / (0.012 if k < 2 else 0.07))
    return s * e * 0.6


# ---------- Effects in the same key ----------
def whoosh(length=0.6, rise=True):
    n = int(length * SR)
    noise = rng.standard_normal(n)
    out = np.zeros(n)
    # Sweep a band of noise up (or down) in a few steps.
    steps = 12
    for k in range(steps):
        a, b = k * n // steps, (k + 1) * n // steps
        x = k / (steps - 1) if rise else 1 - k / (steps - 1)
        centre = 400 * (10 ** (x * 1.0))
        seg = bandpass(noise, centre * 0.6, min(centre * 1.6, SR / 2 - 100))[a:b]
        out[a:b] = seg
    t = np.arange(n) / SR
    shape = np.sin(np.pi * np.clip(t / length, 0, 1)) ** 1.5
    return out * shape * 0.5


def pop(m):
    n = int(0.18 * SR)
    t = np.arange(n) / SR
    f = midi(m) * (1 + 0.6 * np.exp(-t * 60))
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * env(n, 0.002, 0.05)


def tick():
    n = int(0.03 * SR)
    return bandpass(rng.standard_normal(n), 2500, 6000) * env(n, 0.001, 0.006)


def bell(m, length=2.5):
    n = int(length * SR)
    t = np.arange(n) / SR
    f = midi(m)
    s = (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 3)
         + 0.2 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 6))
    return s * env(n, 0.003, 0.9)


# ---------- Arrangement ----------
CHORDS = [  # (pad notes, bass root, arpeggio notes)
    ([53, 57, 60, 64], 41, [65, 69, 72, 76]),  # Fmaj7
    ([55, 59, 62, 64], 43, [67, 71, 74, 76]),  # G6
    ([52, 55, 59, 62], 40, [64, 67, 71, 74]),  # Em7
    ([57, 60, 64, 67], 45, [69, 72, 76, 79]),  # Am7
]
BAR = 4 * BEAT
OUTRO = 18.4
GROOVE_IN = 2.5

bar = 0
t = 0.0
while t < OUTRO:
    notes, root, arp = CHORDS[bar % 4]
    length = min(BAR, OUTRO - t) + 0.4
    add(dry, pad(notes, length), t, 0.32)
    add(send, pad(notes, length), t, 0.10)
    for k in range(8):  # eighth-note arpeggio
        tt = t + k * BEAT / 2
        if tt >= OUTRO:
            break
        pattern = [0, 2, 1, 3, 2, 1, 3, 2]
        g = 0.13 if tt < GROOVE_IN else 0.17
        pan = -0.35 if k % 2 == 0 else 0.35
        p = pluck(arp[pattern[k]])
        add(dry, p, tt, g, pan)
        add(send, p, tt, g * 0.6, pan)
    for k in range(4):
        tt = t + k * BEAT
        if tt < GROOVE_IN or tt >= OUTRO:
            continue
        add(dry, kick(), tt, 0.55)
        add(dry, bass(root, BEAT * 0.9), tt, 0.30)
        if k in (1, 3):
            add(dry, clap(), tt, 0.10, 0.1)
            add(send, clap(), tt, 0.06)
        for h in (0.5,):
            add(dry, shaker(), tt + h * BEAT, 0.06, 0.4)
        add(dry, shaker(0.04), tt, 0.035, -0.4)
    bar += 1
    t += BAR

# Outro: C major add9 bell chord over a held pad.
add(dry, pad([48, 55, 60, 62, 64], DUR - OUTRO), OUTRO, 0.34)
add(send, pad([48, 55, 60, 62, 64], DUR - OUTRO), OUTRO, 0.14)
add(dry, kick(), OUTRO + 0.25, 0.45)
add(dry, bass(36, 2.6), OUTRO + 0.25, 0.30)
for k, m in enumerate([72, 76, 79, 84]):
    b = bell(m, 3.0)
    add(dry, b, OUTRO + 0.25 + k * 0.07, 0.10, -0.3 + k * 0.2)
    add(send, b, OUTRO + 0.25 + k * 0.07, 0.10)

# ---------- Sound effects ----------
for tt, rise in ((2.3, True), (10.72, False), (14.72, True), (18.15, True)):
    w = whoosh(0.65, rise)
    add(dry, w, tt, 0.12)
    add(send, w, tt, 0.10)
for tt, m in ((0.78, 79), (1.32, 72), (1.44, 76), (1.56, 79), (11.35, 72), (11.5, 76), (11.65, 79), (18.65, 84), (19.32, 79)):
    add(dry, pop(m), tt, 0.10)
    add(send, pop(m), tt, 0.06)
for tt in (10.55, 15.95, 17.12):  # cursor clicks
    add(dry, pop(91), tt, 0.06)
    add(dry, tick(), tt, 0.10)
for k in range(11):  # hero tag typing reveal
    add(dry, tick(), 2.9 + k * 0.082, 0.035, 0.2)
for k in range(5):  # typing "david"
    add(dry, tick(), 16.3 + k * 0.11, 0.07, -0.1)
add(dry, bell(79, 1.2), 17.65, 0.06, 0.2)  # "live" chime
add(dry, bell(84, 1.2), 17.75, 0.05, 0.3)
add(send, bell(84, 1.2), 17.75, 0.05)

# ---------- Mix ----------
ir_n = int(1.8 * SR)
ir_t = np.arange(ir_n) / SR
ir = np.stack([rng.standard_normal(ir_n), rng.standard_normal(ir_n)], 1) * np.exp(-ir_t / 0.45)[:, None]
ir[:, 0] = lowpass(ir[:, 0], 5000)
ir[:, 1] = lowpass(ir[:, 1], 5000)
ir /= np.sqrt((ir ** 2).sum(0))
wet = np.stack([fftconvolve(send[:, c], ir[:, c])[:N] for c in range(2)], 1)
mix = dry + 0.55 * wet

# Fades: in under the hook, out at the end.
tt = np.arange(N) / SR
mix *= np.clip(tt / 0.35, 0, 1)[:, None]
mix *= np.clip((DUR - tt) / 1.6, 0, 1)[:, None]

mix = highpass(mix.T, 30).T
mix /= np.max(np.abs(mix)) + 1e-9
mix = np.tanh(mix * 1.2) / np.tanh(1.2) * 0.89  # gentle limiter, peak about -1 dB

from scipy.io import wavfile
wavfile.write(sys.argv[1], SR, (mix * 32767).astype(np.int16))
print("wrote", sys.argv[1])
