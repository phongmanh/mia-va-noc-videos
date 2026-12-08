"""Audition clips for Ông Ngoại / Bà Ngoại. Each unused Kokoro voice says 2 story lines,
in two styles: 'tu-nhien' (a bit slower) and 'gia' (slower + a little lower pitch)."""
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from engine import voice  # noqa: E402

OUT = ROOT / "voice-ong-ba" / "out"
OUT.mkdir(parents=True, exist_ok=True)
CAST = {
    "ba": (["diem_trinh", "mai_loan", "my_yen", "ngoc_huyen"],
           ["Ai ăn cơm? Nói sao con? Nói trống không là hư nha!",
            "Ông ơi… mời Ông xuống ăn cơm… ạ."], 0.94),
    "ong": (["hung_thinh", "phat_tai", "thanh_dat", "tuan_ngoc", "duc_an", "duc_duy", "storyvert"],
            ["Bà… mời tui hả? Có khách hả? Hay… tui quên ngày kỷ niệm?",
             "Bốn mươi năm… giờ mới được Bà mời."], 0.92),
}
gap = lambda s: np.zeros(int(voice.SR * s), np.float32)  # noqa: E731
from engine import sound  # noqa: E402

order = []
for role, (voices, lines, low) in CAST.items():
    gallery = []
    n = 0
    for v in voices:
        for style, speed, extra in (("tu-nhien", 0.9, ""), ("gia", 0.86, f"rubberband=pitch={low}:formant=preserved,")):
            who = f"{role}_{v}_{style}"
            voice.KOKORO[who] = (v, speed, extra)
            clip = np.concatenate([np.concatenate([voice.speak(who, t), gap(0.6)]) for t in lines])
            n += 1
            name = f"{role}_{n:02d}_{v}_{style}"
            sf.write(str(OUT / f"{name}.wav"), clip, voice.SR)
            gallery += [sound.ting(1500, 0.6).astype(np.float32) * 0.5, gap(0.4), clip, gap(0.8)]
            order.append(f"{role} #{n}: {v} ({style}), {len(clip) / voice.SR:.1f}s")
            print(order[-1], flush=True)
    sf.write(str(OUT / f"{role}_gallery.wav"), np.concatenate(gallery), voice.SR)
(OUT / "order.txt").write_text("\n".join(order) + "\n")
for w in OUT.glob("*.wav"):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(w), "-b:a", "128k", str(w.with_suffix(".mp3"))],
                   check=True)
    w.unlink()
print("done")
