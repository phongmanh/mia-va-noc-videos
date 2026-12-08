"""Listen test for the "…" fix: each line is spoken BEFORE (old way: whole line to Kokoro)
then AFTER (new way: voice.speak). Writes out/voice_test/voice_test.mp3 + one mp3 per line."""
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from engine import voice  # noqa: E402

LINES = [
    ("me", "Ông ơi… mời Ông xuống ăn cơm… ạ."),
    ("mia", "Bà ơi cho con xin ly nước ạ… ạ… ạ!"),
    ("bo", "Bà… mời tui hả? Có khách hả?"),
    ("bo", "Vì... ông mệt... giống Bố."),
    ("me", "Bụng Bố… toàn tình thương!"),
    ("mia", "…Mía uống nước."),
]
OUT = Path("out/voice_test")
OUT.mkdir(parents=True, exist_ok=True)


def old_way(who, text):
    """The old path: the whole line straight to Kokoro (it glues the pieces with no pause)."""
    v, speed, extra = voice.KOKORO[who]
    voice.speak(who, "Xin chào.")            # loads the model + voicepack
    voice._kokoro_tts.voicepack = voice._kokoro_packs.get(v) or voice._kokoro_tts.voicepack
    a, _ = voice._kokoro_tts.synthesize(text, speed=speed)
    raw, wav = OUT / "_raw.wav", OUT / "_old.wav"
    sf.write(str(raw), a, 24000)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-af",
                    f"{voice.TRIM},{extra}loudnorm=I=-16:TP=-1.5,aresample={voice.SR}", "-ac", "1", str(wav)],
                   check=True)
    d, _ = sf.read(str(wav), dtype="float32")
    return d


gap = lambda s: np.zeros(int(voice.SR * s), np.float32)  # noqa: E731
allp = []
for i, (who, text) in enumerate(LINES, 1):
    before = old_way(who, text)
    after = voice.speak(who, text)
    print(f"{i}. [{who}] {text}\n   pieces: {voice.ellipsis_pieces(text)}\n"
          f"   before {len(before) / voice.SR:.2f}s, after {len(after) / voice.SR:.2f}s")
    one = np.concatenate([before, gap(1.0), after])
    sf.write(str(OUT / f"line{i}.wav"), one, voice.SR)
    allp += [one, gap(1.6)]
sf.write(str(OUT / "all.wav"), np.concatenate(allp), voice.SR)
for w in OUT.glob("*.wav"):
    if not w.name.startswith("_"):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(w), "-b:a", "128k",
                        str(w.with_suffix(".mp3"))], check=True)
print("done:", sorted(p.name for p in OUT.glob("*.mp3")))
