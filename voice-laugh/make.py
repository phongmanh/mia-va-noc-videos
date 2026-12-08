"""Throwaway: can each character's own Kokoro voice laugh? A few laugh words each, a bit faster."""
import subprocess
import sys
from pathlib import Path

import soundfile as sf

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from engine import voice  # noqa: E402

OUT = ROOT / "voice-laugh" / "out"
OUT.mkdir(parents=True, exist_ok=True)
LAUGHS = {
    "me": ["Hì hì hì!", "Ha ha ha!", "Hi hi, trời ơi!"],
    "ba": ["Hì hì hì!", "Hà hà hà!", "Trời đất ơi, hì hì!"],
    "ong": ["Khà khà khà!", "Hà hà hà!", "Hô hô hô!"],
    "mia": ["Hí hí hí!", "Hi hi hi!", "Ha ha ha!"],
    "bo": ["Ha ha ha!", "Hề hề hề!"],
}
NAMES = {"me": "Me", "ba": "Ba", "ong": "Ong", "mia": "Mia", "bo": "Bo"}
for who, lines in LAUGHS.items():
    v, speed, extra = voice.KOKORO[who]
    voice.KOKORO[who] = (v, round(speed * 1.15, 2), extra)    # laughs are quicker than talking
    for i, text in enumerate(lines, 1):
        a = voice.speak(who, text)
        wav = OUT / f"{NAMES[who]} laugh {i}.wav"
        sf.write(str(wav), a, voice.SR)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), "-b:a", "128k",
                        str(wav.with_suffix(".mp3"))], check=True)
        wav.unlink()
        print(f"{wav.stem}: {text}  ({len(a) / voice.SR:.1f}s)", flush=True)
