"""Vietnamese voices. Main: Kokoro-Vietnamese (offline, runs on the GitHub runner).
Backup 1: Microsoft Edge voices (online). Backup 2: Piper + rubberband pitch. Cached by text."""
import glob
import hashlib
import io
import os
import re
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
    "ba": ("vi-VN-HoaiMyNeural", "-15%", "-15Hz"),
    "ong": ("vi-VN-NamMinhNeural", "-15%", "-12Hz"),
    "ba_noi": ("vi-VN-HoaiMyNeural", "-18%", "-25Hz"),
    "ong_noi": ("vi-VN-NamMinhNeural", "-18%", "-20Hz"),
    "be_bo": ("vi-VN-HoaiMyNeural", "-8%", "+38Hz"),
    "su": ("vi-VN-HoaiMyNeural", "+4%", "+24Hz"),
    "tin": ("vi-VN-NamMinhNeural", "+0%", "+60Hz"),
    "co": ("vi-VN-HoaiMyNeural", "-6%", "+5Hz"),
    "shipper": ("vi-VN-NamMinhNeural", "+2%", "+6Hz"),
}
# Main voices: Kokoro-Vietnamese (chosen Nov 2026). character -> (voice, speed, extra ffmpeg filter)
# Mẹ and Bố are left natural; Mía is a little higher and quicker so she sounds like a small kid.
KOKORO = {
    "me": ("mai_linh", 0.97, ""),
    "bo": ("manh_dung", 0.93, ""),
    "mia": ("thuc_trinh", 1.0, "rubberband=pitch=1.12:tempo=1.06,"),
    # Bà Ngoại / Ông Ngoại (chosen Dec 2026): slower, a little lower, so they sound older than Mẹ / Bố.
    "ba": ("my_yen", 0.86, "rubberband=pitch=0.94:formant=preserved,"),
    "ong": ("duc_duy", 0.86, "rubberband=pitch=0.92:formant=preserved,"),
    # Bà Nội / Ông Nội (Dec 2026): first pick, not yet approved in a listening test.
    "ba_noi": ("mai_loan", 0.86, "rubberband=pitch=0.92:formant=preserved,"),
    "ong_noi": ("duc_an", 0.86, "rubberband=pitch=0.92:formant=preserved,"),
    # Mía's friends and the teacher (27 Dec 2026): first pick, not yet approved in a listening test.
    # Each child has another speaker than Mía, so you can tell who talks with your eyes shut.
    "be_bo": ("diem_trinh", 0.95, "rubberband=pitch=1.20:tempo=1.04,"),
    "su": ("ngoc_huyen", 1.0, "rubberband=pitch=1.16:tempo=1.06,"),
    "tin": ("mai_linh", 0.96, "rubberband=pitch=1.26:tempo=1.02,"),
    "co": ("diem_trinh", 0.95, ""),
    # The delivery man (27 Dec 2026): first pick, not yet approved. A speaker nobody else uses.
    "shipper": ("thanh_dat", 1.0, ""),
}
ENGINE = os.environ.get("VOICE_ENGINE", "kokoro")   # "kokoro", "edge" or "piper"
_kokoro_ok = None
_kokoro_tts = None
_kokoro_packs = {}
TRIM = ("silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
        "silenceremove=start_periods=1:start_threshold=-45dB,areverse,adelay=60,apad=pad_dur=0.08")
_edge_ok = None

# "…" handling (Dec 2026). Kokoro cuts a line at every "…", makes each piece alone and glues them with
# a 50 ms blend and no pause, so "…" sounded like a jump, and tiny pieces ("ạ.", "Bà…") came out broken.
# Now we cut the line ourselves, drop the "…", join 1-word pieces to a neighbour with a comma,
# and put real silence between the pieces.
VOICE_VERSION = "v3"          # bump to remake cached voices
ELLIPSIS = re.compile(r"\s*(?:…|\.{3,})\s*")
PAUSE_S = 0.35                # silence for one "…"
MIN_WORDS = 2                 # pieces shorter than this are joined to a neighbour


def ellipsis_pieces(text: str) -> list[str]:
    """Split a line at "…" / "..." into pieces to speak with a pause between them.
    A "…" at the start or end of the line is dropped. Each piece ends with punctuation."""
    parts = [p.strip() for p in ELLIPSIS.split(text.strip())]
    parts = [p for p in parts if p]
    if not parts:
        return []
    merged: list[str] = []
    for p in parts:
        if merged and len(merged[-1].split()) < MIN_WORDS:      # "Bà…" + "mời tui hả?"
            merged[-1] = merged[-1].rstrip(".,!?") + ", " + p
        elif merged and len(p.split()) < MIN_WORDS:             # "…cơm" + "…ạ."
            merged[-1] = merged[-1].rstrip(".,") + ", " + p
        else:
            merged.append(p)
    out = []
    for i, p in enumerate(merged):
        if not re.search(r"[.!?,]$", p):
            p += "." if i == len(merged) - 1 else ","
        out.append(p)
    return out


def _trim_edges(a: np.ndarray, sr: int, thr: float = 0.006, keep: float = 0.03) -> np.ndarray:
    """Cut silence at both ends of one piece (keep a few ms), so the pause between pieces is exact."""
    idx = np.flatnonzero(np.abs(a) > thr)
    if len(idx) == 0:
        return a
    k = int(keep * sr)
    return a[max(0, idx[0] - k): idx[-1] + k]

# Backup voices (offline): Piper + pitch change. character -> (length_scale, pitch ratio, tempo, extra filter)
CHARS = {
    "me": (1.0, 1.0, 1.05, ""),
    "mia": (1.2, 1.22, 1.0, ""),
    "bo": (1.15, 0.8, 0.97, ""),
    "noc": (1.3, 0.76, 1.0, ",aecho=0.8:0.5:40:0.15"),
    "ba": (1.2, 0.92, 1.0, ""),
    "ong": (1.2, 0.72, 1.0, ""),
    "ba_noi": (1.25, 0.88, 1.0, ""),
    "ong_noi": (1.25, 0.76, 1.0, ""),
    "be_bo": (1.25, 1.34, 1.0, ""),
    "su": (1.1, 1.28, 1.0, ""),
    "tin": (1.2, 1.1, 1.0, ""),
    "co": (1.1, 0.95, 1.0, ""),
    "shipper": (1.05, 0.88, 1.0, ""),
}

_voice = None

# Laughs (Dec 2026): each character's own voice says a short laugh, a little faster than talking.
# Liam picked these from a listening test. Mẹ has none yet (her laugh stays silent on screen).
LAUGH = {"bo": "Ha ha ha!", "mia": "Hí hí hí!", "ong": "Hà hà hà!", "ba": "Hì hì hì!",
         "ong_noi": "Khà khà khà!", "ba_noi": "Hí hí hí!",
         "be_bo": "Hi hi hi!", "su": "Hí hí hí!", "tin": "Ha ha ha!", "shipper": "Ha ha ha!"}
LAUGH_SPEED = 1.15
for _w in list(KOKORO):
    _v, _sp, _ex = KOKORO[_w]
    KOKORO[_w + "_laugh"] = (_v, round(_sp * LAUGH_SPEED, 2), _ex)
for _d in (EDGE, CHARS):
    for _w in list(_d):
        _d[_w + "_laugh"] = _d[_w]


def laugh(who: str, text: str | None = None):
    """Laugh audio for one character, or None if they have no laugh voice."""
    text = text or LAUGH.get(who)
    if not text or who + "_laugh" not in KOKORO:
        return None
    return speak(who + "_laugh", text)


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


# Vietnamese words spelled like English ones (30 Dec 2026). The phonemizer reads a line word by word, and a lone "to",
# "no", "bay", "leo", "bin", "may" was looked up as English ("too", "no", "bay"...). prefer_vi asks for the Vietnamese
# reading; READ_AS covers the few words it still gets wrong; LOANWORDS are fine the English way.
READ_AS = {"pin": "pˈin", "alô": "ˈaː lˈo", "hihi": "hˈi hˈi", "noel": "nˈo ˈɛn"}
LOANWORDS = {"boss", "facebook", "video", "remote", "size", "yeah", "woa"}
_g2p = None


class _PreferVi:
    def __init__(self):
        from vig2p.core import create_backend
        self.b = create_backend()

    def run(self, word):
        return self.b.run(word, prefer_vi=True)


def phonemize(text: str) -> str:
    """Line -> sounds, every word read as Vietnamese."""
    global _g2p
    from vig2p.core import WORD_RE, phonemize_text, tokenize_text
    _g2p = _g2p or _PreferVi()
    return "".join(READ_AS.get(t.lower()) or (phonemize_text(t, backend=_g2p) if WORD_RE.match(t) else
                   (" " if t.isspace() else phonemize_text(t, backend=_g2p))) for t in tokenize_text(text)).strip()


def english_words(text: str) -> list[str]:
    """Words of a line that still come out the English way. A word is Vietnamese when it sounds like itself
    with a tone mark added ("to" / "tò")."""
    import unicodedata
    try:
        from vig2p.core import WORD_RE, tokenize_text
    except ImportError:            # no Kokoro here (backup voices only): nothing to check
        return []
    bare = lambda ph: re.sub("[↘↗↓→ʔˈˌ ]", "", ph)
    out = []
    for w in dict.fromkeys(t.lower() for t in tokenize_text(text) if WORD_RE.match(t)):
        if w in LOANWORDS or w in READ_AS or re.search("[\u0300\u0301\u0303\u0309\u0323]", unicodedata.normalize("NFD", w)):
            continue
        toned = {unicodedata.normalize("NFC", w[:i + 1] + "\u0300" + w[i + 1:])
                 for i, c in enumerate(w) if c in "aeiouyăâêôơư"}
        if toned and bare(phonemize(w)) not in {bare(phonemize(t)) for t in toned}:
            out.append(w)
    return out


def _kokoro(who, text, out):
    """Kokoro-Vietnamese voice -> trimmed 48 kHz wav. Returns True on success."""
    global _kokoro_ok, _kokoro_tts
    if ENGINE != "kokoro" or _kokoro_ok is False:
        return False
    try:
        import soundfile as sf
        import torch
        from huggingface_hub import hf_hub_download
        import kokoro_vietnamese.core
        from kokoro_vietnamese import KokoroVietnamese
        from kokoro_vietnamese.core import DEFAULT_HF_REPO_ID, VOICES
        kokoro_vietnamese.core.phonemize = phonemize      # their own reads "to" as English
        v, speed, extra = KOKORO[who]
        if _kokoro_tts is None:
            _kokoro_tts = KokoroVietnamese(device="cpu", voice=v)
        if v not in _kokoro_packs:
            path = hf_hub_download(DEFAULT_HF_REPO_ID, VOICES[v]["filename"])
            _kokoro_packs[v] = torch.load(path, map_location="cpu", weights_only=True)
        _kokoro_tts.voicepack = _kokoro_packs[v]
        pieces = ellipsis_pieces(text) or [text]
        chunks = []
        for i, p in enumerate(pieces):
            a, _ = _kokoro_tts.synthesize(p, speed=speed)
            if len(pieces) > 1:
                a = _trim_edges(np.asarray(a, np.float32), 24000)
                if i:
                    chunks.append(np.zeros(int(24000 * PAUSE_S), np.float32))
            chunks.append(np.asarray(a, np.float32))
        audio = np.concatenate(chunks)
        raw = out.with_name(out.stem + "_raw.wav")
        sf.write(str(raw), audio, 24000)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-af",
                        f"{TRIM},{extra}loudnorm=I=-16:TP=-1.5,aresample={SR}", "-ac", "1",
                        "-c:a", "pcm_s16le", str(out)], check=True)
        raw.unlink(missing_ok=True)
        _kokoro_ok = True
        return True
    except Exception as e:
        print(f"kokoro voice failed: {str(e)[:200]}")
        if _kokoro_ok is None:
            _kokoro_ok = False    # never worked in this run: use the Edge / Piper backups
            print("::warning::Kokoro voices unavailable, using backup voices")
        return False


def _edge(who, text, out):
    """Edge neural voice -> trimmed 48 kHz wav. Returns True on success."""
    global _edge_ok
    if ENGINE == "piper" or _edge_ok is False:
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
    """Return mono float32 audio at 48 kHz for one line (Kokoro, else Edge, else Piper).
    Nóc only barks."""
    if who == "noc" and BARKS:
        return bark_line(text)
    CACHE.mkdir(parents=True, exist_ok=True)
    if ENGINE == "kokoro":
        key = hashlib.sha1(f"kokoro|{VOICE_VERSION}|{who}|{text}|{KOKORO[who]}|{PAUSE_S}".encode()).hexdigest()[:16]
        out = CACHE / f"{key}.wav"
        if out.exists() or _kokoro(who, text, out):
            w = wave.open(str(out))
            return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    if ENGINE in ("kokoro", "edge"):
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
            _piper().synthesize_wav(", ".join(ellipsis_pieces(text)) or text, w, syn_config=SynthesisConfig(length_scale=ls))
        raw = CACHE / f"{key}_raw.wav"
        raw.write_bytes(buf.getvalue())
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-af",
                        f"rubberband=pitch={pitch}:tempo={tempo}:formant=preserved{extra},"
                        f"loudnorm=I=-16:TP=-1.5,aresample={SR}", "-ac", "1", str(out)], check=True)
        raw.unlink()
    w = wave.open(str(out))
    return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
