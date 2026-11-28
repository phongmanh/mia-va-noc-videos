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

# character -> (length_scale, pitch ratio, tempo, extra ffmpeg filter)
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


def speak(who: str, text: str) -> np.ndarray:
    """Return mono float32 audio at 48 kHz for one line."""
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
