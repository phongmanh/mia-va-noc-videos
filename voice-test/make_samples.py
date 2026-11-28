"""Voice test: the same short Mía và Nóc scene read by different voice engines.

Usage: python voice-test/make_samples.py edge|kokoro|vieneu
Writes voice-test/out/<engine>_scene.mp3 and voice-test/out/<engine>_gallery/*.mp3
(the gallery is every built-in voice saying one line, so you can pick favourites).
"""
import asyncio
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

ENGINE = sys.argv[1]
STYLED = len(sys.argv) > 2 and sys.argv[2] == "styled"
HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
TMP = HERE / "tmp" / ENGINE
OUT.mkdir(parents=True, exist_ok=True)
TMP.mkdir(parents=True, exist_ok=True)
(OUT / f"{ENGINE}_gallery").mkdir(exist_ok=True)

# Lines from episode hn01 (đánh răng). Nóc only barks, so he is left out.
SCENE = [
    ("me", "Mía ơi, đánh răng đi ngủ nào!"),
    ("mia", "Hông chịu đâu!"),
    ("bo", "Để bố bắt... ui da, mệt quá."),
    ("mia", "Mía cũng muốn làm bót!"),
    ("mia", "Bố chưa đánh răng!"),
    ("bo", "Dạ... vâng ạ."),
]
GALLERY_LINE = "Mía ơi, đánh răng đi ngủ nào! Hông chịu đâu!"

# Child voice for Mía: an adult female voice with the pitch raised (same trick the project uses).
MIA_FILTER = "rubberband=pitch=1.18:tempo=1.0"


def post(src: Path, dst: Path, extra: str = ""):
    """Trim silence, apply optional filter, loudness-normalise, 48 kHz mono wav."""
    af = ("silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
          "silenceremove=start_periods=1:start_threshold=-45dB,areverse")
    if extra:
        af += "," + extra
    af += ",loudnorm=I=-16:TP=-1.5,aresample=48000"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-af", af,
                    "-ac", "1", str(dst)], check=True)


def to_mp3(src: Path, dst: Path):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src),
                    "-codec:a", "libmp3lame", "-q:a", "3", str(dst)], check=True)


def join(parts, dst: Path, gap=0.35):
    audio = []
    for p in parts:
        a, sr = sf.read(str(p), dtype="float32")
        audio += [a, np.zeros(int(48000 * gap), np.float32)]
    wav = TMP / "scene.wav"
    sf.write(str(wav), np.concatenate(audio), 48000)
    to_mp3(wav, dst)


# ---------------- engines: each gives synth(cast_voice, text, out_wav) + list of voices

if ENGINE == "edge":
    import edge_tts
    CAST = {"me": ("vi-VN-HoaiMyNeural", "+0%", "+0Hz"),
            "bo": ("vi-VN-NamMinhNeural", "-12%", "-4Hz"),
            "mia": ("vi-VN-HoaiMyNeural", "-5%", "+30Hz")}   # exactly what engine/voice.py uses now
    VOICES = ["vi-VN-HoaiMyNeural", "vi-VN-NamMinhNeural"]

    def synth(voice, text, out):
        v, rate, pitch = voice if isinstance(voice, tuple) else (voice, "+0%", "+0Hz")
        mp3 = out.with_suffix(".mp3")
        asyncio.run(edge_tts.Communicate(text, v, rate=rate, pitch=pitch).save(str(mp3)))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mp3), str(out)], check=True)
    MIA_EXTRA = ""          # Edge already raises Mía's pitch itself

elif ENGINE == "kokoro":
    import torch
    from huggingface_hub import hf_hub_download
    from kokoro_vietnamese import KokoroVietnamese
    from kokoro_vietnamese.core import DEFAULT_HF_REPO_ID, VOICES as KV
    tts = KokoroVietnamese(device="cpu", voice="mai_linh")
    packs = {}
    CAST = {"me": "mai_linh", "bo": "manh_dung", "mia": "ngoc_huyen"}
    VOICES = sorted(KV)

    def synth(voice, text, out):
        if voice not in packs:
            path = hf_hub_download(DEFAULT_HF_REPO_ID, KV[voice]["filename"])
            packs[voice] = torch.load(path, map_location="cpu", weights_only=True)
        tts.voicepack = packs[voice]
        audio, _ = tts.synthesize(text)
        sf.write(str(out), audio, 24000)
    MIA_EXTRA = MIA_FILTER

elif ENGINE == "vieneu":
    from vieneu import Vieneu
    tts = Vieneu()          # v3 Turbo, CPU/ONNX
    CAST = {"me": "Mai Anh", "bo": "Hải Đăng", "mia": "Ngọc Trân"}
    VOICES = []
    for v in tts.list_preset_voices():
        VOICES.append(v[1] if isinstance(v, (tuple, list)) else v)

    def synth(voice, text, out):
        audio = tts.infer(text, voice=voice)
        tts.save(audio, str(out))
    MIA_EXTRA = MIA_FILTER

else:
    sys.exit(f"unknown engine {ENGINE}")

# Styled cast: picked by measured pitch / liveliness / pace to fit
# Mía = cheeky small kid, Mẹ = gentle mom, Bố = sleepy put-upon dad.
STYLE_FX = {  # per character: ffmpeg filter (pitch with formants shifted = smaller "body", tempo)
    "mia": "rubberband=pitch=1.22:tempo=1.06",
    "me": "rubberband=tempo=0.97",
    "bo": "rubberband=pitch=0.97:tempo=0.9",
}
if STYLED:
    if ENGINE == "kokoro":
        CAST = {"me": "my_yen", "bo": "thanh_dat", "mia": "thuc_trinh"}
        STYLE_FX["mia"] = "rubberband=pitch=1.12:tempo=1.06"   # already the highest voice
    elif ENGINE == "vieneu":
        CAST = {"me": "Kim Thanh", "bo": "Thái Sơn", "mia": "Trúc Ly"}
        SCENE = [(w, t.replace("ui da, mệt quá", "ui da [thở dài] mệt quá")
                       .replace("Dạ... vâng ạ.", "Dạ... [thở dài] vâng ạ.")) for w, t in SCENE]
print("voices:", VOICES)
print("cast:", CAST)

# Scene
parts = []
for i, (who, text) in enumerate(SCENE):
    raw, clean = TMP / f"line{i}_raw.wav", TMP / f"line{i}.wav"
    synth(CAST[who], text, raw)
    post(raw, clean, STYLE_FX[who] if STYLED else (MIA_EXTRA if who == "mia" else ""))
    parts.append(clean)
join(parts, OUT / f"{ENGINE}{'_styled' if STYLED else ''}_scene.mp3")
print("scene done")
if STYLED:
    sys.exit(0)

# Gallery: every voice, plain (no pitch change)
for v in VOICES:
    safe = "".join(c if c.isalnum() else "_" for c in str(v))
    raw, clean = TMP / f"g_{safe}_raw.wav", TMP / f"g_{safe}.wav"
    try:
        synth(v, GALLERY_LINE, raw)
        post(raw, clean)
        to_mp3(clean, OUT / f"{ENGINE}_gallery" / f"{safe}.mp3")
    except Exception as e:
        print(f"gallery voice {v} failed: {e}")
print("gallery done")
