"""Vietnamese voices: Piper (vi_VN-vais1000-medium) + rubberband pitch per character. Cached by text."""
import glob
import hashlib
import io
import os
import subprocess
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
MODEL_DIR = Path(os.environ.get("VOICE_DIR", ROOT / "models" / "vits-piper-vi_VN-vais1000-medium"))
CACHE = ROOT / "out" / "voice_cache"
SR = 48000
MODEL_URL = ("https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/"
             "vits-piper-vi_VN-vais1000-medium.tar.bz2")

# Main voices: Microsoft Edge neural voices (natural; needs internet, works on GitHub Actions).
# character -> (voice, rate, pitch)
EDGE = {
    "me": ("vi-VN-HoaiMyNeural", "+0%", "+0Hz"),
    "bo": ("vi-VN-NamMinhNeural", "-12%", "-4Hz"),
    "mia": ("vi-VN-HoaiMyNeural", "-5%", "+30Hz"),
    "noc": ("vi-VN-NamMinhNeural", "-20%", "-25Hz"),
}
ENGINE = os.environ.get("VOICE_ENGINE", "edge")   # "edge" or "piper"
TRIM = ("silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
        "silenceremove=start_periods=1:start_threshold=-45dB,areverse,adelay=60,apad=pad_dur=0.08")
_edge_ok = None

# Backup voices (offline): Piper + pitch change. character -> (length_scale, pitch ratio, tempo, extra filter)
CHARS = {
    "me": (1.0, 1.0, 1.05, ""),
    "mia": (1.2, 1.22, 1.0, ""),
    "bo": (1.15, 0.8, 0.97, ""),
    "noc": (1.3, 0.76, 1.0, ",aecho=0.8:0.5:40:0.15"),
}

_voice = None


def ensure_model():
    if MODEL_DIR.exists():
        return
    MODEL_DIR.parent.mkdir(parents=True, exist_ok=True)
    tar = MODEL_DIR.parent / "voice.tar.bz2"
    subprocess.run(["curl", "-sSL", "-o", str(tar), MODEL_URL], check=True)
    subprocess.run(["tar", "xjf", str(tar), "-C", str(MODEL_DIR.parent)], check=True)
    tar.unlink()


def _piper():
    global _voice
    if _voice is None:
        ensure_model()
        from piper import PiperVoice
        _voice = PiperVoice.load(glob.glob(str(MODEL_DIR / "*.onnx"))[0])
    return _voice


def _edge(who, text, out):
    """Edge neural voice -> trimmed 48 kHz wav. Returns True on success."""
    global _edge_ok
    if ENGINE != "edge" or _edge_ok is False:
        return False
    import asyncio
    try:
        import edge_tts
    except ImportError:
        _edge_ok = False
        return False
    v, rate, pitch = EDGE[who]
    mp3 = out.with_suffix(".mp3")
    for attempt in range(3):
        try:
            asyncio.run(edge_tts.Communicate(text, v, rate=rate, pitch=pitch).save(str(mp3)))
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mp3), "-af",
                            f"{TRIM},loudnorm=I=-16:TP=-1.5,aresample={SR}", "-ac", "1", str(out)], check=True)
            mp3.unlink(missing_ok=True)
            _edge_ok = True
            return True
        except Exception as e:  # network / service problem
            print(f"edge voice failed ({attempt + 1}/3): {str(e)[:120]}")
    mp3.unlink(missing_ok=True)
    if _edge_ok is None:
        _edge_ok = False          # never worked in this run: use Piper for everything
        print("::warning::Edge voices unavailable, using backup Piper voices")
    return False


BARKS = sorted((ROOT / "assets" / "sfx").glob("bark_*.wav"))


def _wav(path):
    w = wave.open(str(path))
    return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768


def bark_line(text: str) -> np.ndarray:
    """Nóc never talks: 2-3 small barks, then quiet time so people can read his subtitle."""
    n = 2 if len(text.split()) <= 6 else 3
    seed = int(hashlib.sha1(text.encode()).hexdigest(), 16)
    parts = []
    for k in range(n):
        parts.append(_wav(BARKS[(seed + k) % len(BARKS)]) * (1.0 if k == 0 else 0.9))
        parts.append(np.zeros(int(SR * (0.13 + 0.05 * ((seed >> k) & 1))), np.float32))
    audio = np.concatenate(parts)
    read = max(1.6, 0.065 * len(text))
    if len(audio) < read * SR:
        audio = np.concatenate([audio, np.zeros(int(read * SR) - len(audio), np.float32)])
    return audio


def speak(who: str, text: str) -> np.ndarray:
    """Return mono float32 audio at 48 kHz for one line (Edge voice, else Piper backup).
    Nóc only barks."""
    if who == "noc" and BARKS:
        return bark_line(text)
    CACHE.mkdir(parents=True, exist_ok=True)
    if ENGINE == "edge":
        key = hashlib.sha1(f"edge|{who}|{text}|{EDGE[who]}".encode()).hexdigest()[:16]
        out = CACHE / f"{key}.wav"
        if out.exists() or _edge(who, text, out):
            w = wave.open(str(out))
            return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    ls, pitch, tempo, extra = CHARS[who]
    key = hashlib.sha1(f"{who}|{text}|{CHARS[who]}".encode()).hexdigest()[:16]
    CACHE.mkdir(parents=True, exist_ok=True)
    out = CACHE / f"{key}.wav"
    if not out.exists():
        from piper import SynthesisConfig
        buf = io.BytesIO()
        with wave.open(buf, "wb") as w:
            _piper().synthesize_wav(text, w, syn_config=SynthesisConfig(length_scale=ls))
        raw = CACHE / f"{key}_raw.wav"
        raw.write_bytes(buf.getvalue())
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-af",
                        f"rubberband=pitch={pitch}:tempo={tempo}:formant=preserved{extra},"
                        f"loudnorm=I=-16:TP=-1.5,aresample={SR}", "-ac", "1", str(out)], check=True)
        raw.unlink()
    w = wave.open(str(out))
    return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
