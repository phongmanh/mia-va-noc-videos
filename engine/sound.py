"""Generated sound effects and background music (no sample files needed)."""
import numpy as np

SR = 48000
_rng = np.random.default_rng(1)


def _env(d, a=0.005, r=4.0):
    m = int(d * SR)
    e = np.ones(m, np.float32)
    ai = max(1, int(a * SR))
    e[:ai] = np.linspace(0, 1, ai)
    return e * np.exp(-np.linspace(0, 1, m) * r)


def ting(f=2000, d=0.9):
    k = np.arange(int(d * SR)) / SR
    return ((np.sin(2 * np.pi * f * k) + 0.5 * np.sin(2 * np.pi * f * 2.01 * k)) * _env(d, r=5) * 0.35).astype(np.float32)


def boing(d=0.6):
    k = np.arange(int(d * SR)) / SR
    f = 380 * np.exp(-k * 2.2) + 120 + 60 * np.sin(k * 40)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(d, r=3) * 0.45).astype(np.float32)


def whoosh(d=0.5):
    x = _rng.normal(0, 1, int(d * SR)).astype(np.float32)
    x = np.convolve(x, np.ones(30) / 30, "same")
    return (x * np.sin(np.linspace(0, np.pi, len(x))) * 0.5).astype(np.float32)


def thud(d=0.35):
    k = np.arange(int(d * SR)) / SR
    return (np.sin(2 * np.pi * (90 - 50 * k) * k) * _env(d, r=9) * 0.9).astype(np.float32)


def drum():
    """Two quick hits on a small toy drum."""
    out = np.zeros(int(0.5 * SR), np.float32)
    for i, f in enumerate((210, 175)):
        k = np.arange(int(0.24 * SR)) / SR
        x = np.sin(2 * np.pi * (f - 120 * k) * k) * _env(0.24, 0.002, 8) * 0.8
        x[:int(0.02 * SR)] += _rng.normal(0, 0.18, int(0.02 * SR))
        j = int(i * 0.2 * SR)
        out[j:j + len(x)] += x[:len(out) - j].astype(np.float32)
    return out


def step(d=0.06, g=0.25):
    x = _rng.normal(0, 1, int(d * SR)).astype(np.float32)
    x = np.convolve(x, np.ones(8) / 8, "same")
    return (x * _env(d, r=12) * g).astype(np.float32)


def brush(d):
    x = _rng.normal(0, 1, int(d * SR)).astype(np.float32)
    x = x - np.convolve(x, np.ones(6) / 6, "same")
    k = np.arange(len(x)) / SR
    return (x * (0.5 + 0.5 * np.sin(2 * np.pi * 3.5 * k)) ** 2 * 0.12).astype(np.float32)


def pop(d=0.15):
    k = np.arange(int(d * SR)) / SR
    return (np.sin(2 * np.pi * (600 + 900 * k / d) * k) * _env(d, r=10) * 0.4).astype(np.float32)


def jingle():
    out = np.zeros(int(0.6 * SR), np.float32)
    for i in range(3):
        x = ting(3100 + i * 160, 0.35) * 0.25
        j = int(i * 0.07 * SR)
        out[j:j + len(x)] += x
    return out


def snore(d=1.6):
    k = np.arange(int(d * SR)) / SR
    x = _rng.normal(0, 1, len(k)).astype(np.float32)
    x = np.convolve(x, np.ones(40) / 40, "same")
    return (x * (np.sin(np.pi * k / d) ** 2) * (0.6 + 0.4 * np.sin(2 * np.pi * 30 * k)) * 0.8).astype(np.float32)


def sad(d=1.2):  # wah-wah trombone
    out = []
    for i, f in enumerate((294, 277, 262, 247)):
        dd = d / 4 if i < 3 else d / 2
        k = np.arange(int(dd * SR)) / SR
        vib = 1 + 0.02 * np.sin(2 * np.pi * 6 * k) * (i == 3)
        out.append(np.sign(np.sin(2 * np.pi * f * vib * k)) * 0.12 * _env(dd, 0.02, 2))
    return np.concatenate(out).astype(np.float32)


def tada():
    out = np.zeros(int(1.4 * SR), np.float32)
    for i, f in enumerate((523, 659, 784, 1047)):
        x = ting(f, 1.0) * 0.5
        j = int(i * 0.09 * SR)
        out[j:j + len(x)] += x[:len(out) - j]
    return out


def bark():
    import wave
    from pathlib import Path
    f = sorted((Path(__file__).resolve().parent.parent / "assets" / "sfx").glob("bark_*.wav"))
    if not f:
        return pop()
    w = wave.open(str(f[_rng.integers(len(f))]))
    return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768


def growl(d=0.9):
    """A small dog's low warning growl."""
    t = np.arange(int(SR * d)) / SR
    f = 95 + 12 * np.sin(2 * np.pi * 2.2 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = sum(np.sin(k * ph) / k for k in range(1, 9))
    rasp = 0.55 + 0.45 * np.sign(np.sin(2 * np.pi * 27 * t)) * np.abs(np.sin(2 * np.pi * 27 * t)) ** 0.5
    return (x * rasp * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 0.6 * 0.28).astype(np.float32)


def cheer(d=2.2):
    """People in the street cheering, heard from the balcony."""
    n = int(d * SR)
    k = np.arange(n) / SR
    rng = np.random.default_rng(7)
    out = np.zeros(n)
    for _ in range(26):
        f = rng.uniform(260, 620) * (1 + 0.12 * np.sin(2 * np.pi * rng.uniform(0.3, 1.1) * k + rng.uniform(0, 6)))
        ph = 2 * np.pi * np.cumsum(f) / SR
        out += (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph)) * (0.6 + 0.4 * np.sin(2 * np.pi * rng.uniform(2, 6) * k))
    air = np.convolve(rng.normal(0, 1, n), np.ones(12) / 12, "same") * 14
    return ((out + air) / 60 * np.sin(np.pi * np.clip(k / d, 0, 1)) ** 0.7 * 0.5).astype(np.float32)


SFX = {"cheer": cheer, "bark": bark, "growl": growl, "ting": lambda: ting(2600, 1.0), "boing": boing, "whoosh": lambda: whoosh(0.6), "thud": thud, "drum": drum,
       "pop": pop, "jingle": jingle, "snore": snore, "sad": sad, "tada": tada,
       "ding": lambda: ting(1500, 0.6)}


def _pluck(f, d=0.9):
    m = int(d * SR)
    p = int(SR / f)
    buf = _rng.uniform(-1, 1, p).astype(np.float32)
    out = np.zeros(m, np.float32)
    for i in range(m):
        out[i] = buf[i % p]
        buf[i % p] = 0.5 * (buf[i % p] + buf[(i + 1) % p]) * 0.996
    return out * 0.25


CHORDS = {"C": [261.6, 329.6, 392.0], "Am": [220.0, 261.6, 329.6], "F": [174.6, 220.0, 261.6],
          "G": [196.0, 246.9, 293.7], "Dm": [146.8, 174.6, 220.0], "Em": [164.8, 196.0, 246.9]}
STYLES = {  # series -> (chord progression, bpm)
    "hoc-ngoan": (["C", "Am", "F", "G"], 104),
    "funny": (["C", "G", "Am", "F"], 120),
    "bo-hay-me": (["F", "G", "Em", "Am"], 112),
}


def music(length, series):
    prog, bpm = STYLES.get(series, STYLES["hoc-ngoan"])
    n = int(length * SR)
    out = np.zeros(n, np.float32)
    cache = {}
    half = 60 / bpm / 2
    b, t = 0, 0.0
    while t < length:
        ch = CHORDS[prog[(b // 8) % len(prog)]]
        f = ch[[0, 1, 2, 1][b % 4]] * (2 if b % 8 in (3, 7) else 1)
        x = cache.setdefault(f, _pluck(f))
        i = int(t * SR)
        out[i:i + len(x)] += x[:max(0, n - i)]
        if b % 4 == 0:
            bass = ch[0] / 2
            y = cache.setdefault(bass, _pluck(bass, 1.6))
            out[i:i + len(y)] += y[:max(0, n - i)] * 0.9
        b += 1
        t += half
    return out
