"""Longer Kokoro test: dialogue of 3 real episodes with the styled cast.
Nóc barks (same bark files the videos use). Output: voice-test/out/kokoro_long_test.mp3"""
import hashlib
import sys
import json
import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf
import torch
from huggingface_hub import hf_hub_download
from kokoro_vietnamese import KokoroVietnamese
from kokoro_vietnamese.core import DEFAULT_HF_REPO_ID, VOICES as KV

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "voice-test" / "out"
TMP = ROOT / "voice-test" / "tmp" / "long"
OUT.mkdir(parents=True, exist_ok=True)
TMP.mkdir(parents=True, exist_ok=True)
SR = 48000

EPISODES = ["fn02-ai-an-keo", "hn01b-vi-sao-danh-rang", "fn03-bo-trong-con"]
# Mẹ and Bố: no after-processing (sounds more natural); Bố slowed with Kokoro's own speed.
VARIANT = sys.argv[1] if len(sys.argv) > 1 else "a"
CAST = {"a": {"me": "my_yen", "bo": "thanh_dat", "mia": "thuc_trinh"},
        "b": {"me": "mai_linh", "bo": "manh_dung", "mia": "thuc_trinh"}}[VARIANT]
SPEED = {"me": 0.97, "bo": 0.93, "mia": 1.0}
FX = {"mia": "rubberband=pitch=1.12:tempo=1.06,", "me": "", "bo": ""}
TRIM = ("silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
        "silenceremove=start_periods=1:start_threshold=-45dB,areverse")
BARKS = sorted((ROOT / "assets" / "sfx").glob("bark_*.wav"))

tts = KokoroVietnamese(device="cpu", voice="my_yen")
packs = {}


def load(path):
    a, sr = sf.read(str(path), dtype="float32")
    if a.ndim > 1:
        a = a.mean(axis=1)
    if sr != SR:
        tmp = TMP / "rs.wav"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(path), "-ar", str(SR), "-ac", "1", str(tmp)], check=True)
        a, _ = sf.read(str(tmp), dtype="float32")
    return a


def speak(who, text, i):
    v = CAST[who]
    if v not in packs:
        packs[v] = torch.load(hf_hub_download(DEFAULT_HF_REPO_ID, KV[v]["filename"]), map_location="cpu", weights_only=True)
    tts.voicepack = packs[v]
    audio, _ = tts.synthesize(text, speed=SPEED[who])
    raw, out = TMP / f"{i}_raw.wav", TMP / f"{i}.wav"
    sf.write(str(raw), audio, 24000)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-af",
                    f"{TRIM},{FX[who]}loudnorm=I=-16:TP=-1.5,aresample={SR}", "-ac", "1", str(out)], check=True)
    return load(out)


def bark(text):
    seed = int(hashlib.sha1(text.encode()).hexdigest(), 16)
    n = 2 if len(text.split()) <= 6 else 3
    parts = []
    for k in range(n):
        parts += [load(BARKS[(seed + k) % len(BARKS)]) * (1.0 if k == 0 else 0.9),
                  np.zeros(int(SR * 0.15), np.float32)]
    return np.concatenate(parts)


track, i = [], 0
for ep in EPISODES:
    d = json.loads((ROOT / "episodes" / f"{ep}.json").read_text())
    print("==", d["title"])
    for sc in d["scenes"]:
        for e in sorted(sc["events"], key=lambda e: e[0]):
            if e[2] != "say":
                continue
            who, text = e[1], (e[5] if len(e) > 5 else e[3])
            print(f"  {who}: {text}")
            track += [bark(text) if who == "noc" else speak(who, text, i), np.zeros(int(SR * 0.4), np.float32)]
            i += 1
    track.append(np.zeros(int(SR * 1.3), np.float32))   # gap between episodes

wav = TMP / "long.wav"
sf.write(str(wav), np.concatenate(track), SR)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), "-codec:a", "libmp3lame", "-q:a", "3",
                str(OUT / f"kokoro_long_natural_{VARIANT}.mp3")], check=True)
print("done")
