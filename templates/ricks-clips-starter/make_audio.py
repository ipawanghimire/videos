#!/usr/bin/env python3
"""Synthesize storytelling underscore + frame-synced SFX + -14.1 LUFS master mix."""
import subprocess
from pathlib import Path
import numpy as np
import soundfile as sf

SR = 48000
FPS = 30
TOTAL_FRAMES = 588
N = int(SR * (TOTAL_FRAMES / FPS))

base = Path(__file__).resolve().parent
audio_dir = base / "public" / "audio"
vo_path = audio_dir / "vo_tight.wav"
raw_mix_path = audio_dir / "mix_raw.wav"
final_mix_path = audio_dir / "mix.wav"

vo, vo_sr = sf.read(str(vo_path), dtype="float32")
if vo.ndim > 1:
    vo = vo.mean(axis=1)
assert vo_sr == SR, f"Expected {SR}Hz, got {vo_sr}"

mix_vo = np.zeros(N, dtype=np.float32)
copy_len = min(len(vo), N)
mix_vo[:copy_len] = vo[:copy_len]


def add_at(buf: np.ndarray, sig: np.ndarray, frame: int, gain: float = 1.0) -> None:
    i0 = int(round((frame / FPS) * SR))
    if i0 >= len(buf):
        return
    end = min(len(buf), i0 + len(sig))
    buf[i0:end] += sig[: end - i0] * gain


def synth_music() -> np.ndarray:
    t = np.arange(N, dtype=np.float32) / SR
    music = np.zeros(N, dtype=np.float32)

    # Chord progression in Hz (warm Rhodes/marimba pluck + soft pad)
    # 0-3.7s: curious Am9 | 3.7-8.3s: bright optimistic Fmaj7 -> G6 | 8.3-19.6s: reflective Dm9 -> Am9 -> Em7 -> Am
    chords = [
        (0.0, 1.93, [220.0, 261.63, 329.63, 392.0]),     # Am7
        (1.93, 3.73, [174.61, 220.0, 261.63, 329.63]),   # Fmaj7
        (3.73, 6.0, [261.63, 329.63, 392.0, 493.88]),    # Cmaj7 (luxury!)
        (6.0, 8.33, [293.66, 369.99, 440.0, 523.25]),    # D7/G bright
        (8.33, 12.4, [146.83, 220.0, 261.63, 329.63]),   # Dm9 (weird turn)
        (12.4, 16.5, [164.81, 246.94, 293.66, 392.0]),   # Em7 (treadmill)
        (16.5, 19.6, [110.0, 220.0, 261.63, 329.63]),    # Am deep payoff
    ]
    for s_sec, e_sec, freqs in chords:
        i0, i1 = int(s_sec * SR), min(N, int(e_sec * SR))
        lt = np.arange(i1 - i0, dtype=np.float32) / SR
        env = np.minimum(lt / 0.18, 1.0) * np.minimum((lt[-1] - lt) / 0.25, 1.0)
        pad = np.zeros_like(lt)
        for f in freqs:
            pad += 0.22 * np.sin(2 * np.pi * f * lt) + 0.06 * np.sin(2 * np.pi * (f * 2) * lt)
        music[i0:i1] += pad * env * 0.14

        # Subtle rhythmic storytelling pluck every 0.45s
        step = 0.45
        k = 0
        while k * step < (e_sec - s_sec - 0.1):
            p0 = i0 + int(k * step * SR)
            plen = min(int(0.32 * SR), N - p0)
            if plen > 0:
                pt = np.arange(plen, dtype=np.float32) / SR
                f = freqs[k % len(freqs)] * 2.0
                penv = np.exp(-pt * 11.0) * np.minimum(pt / 0.008, 1.0)
                music[p0 : p0 + plen] += np.sin(2 * np.pi * f * pt) * penv * 0.075
            k += 1

    # Gentle fade out on last 0.4s
    fade = int(0.4 * SR)
    music[-fade:] *= np.linspace(1.0, 0.0, fade, dtype=np.float32)
    return music


def synth_sfx() -> np.ndarray:
    rng = np.random.default_rng(42)
    sfx = np.zeros(N, dtype=np.float32)

    # 1. Phone bank alert double-chime (frame 16: "$100M")
    t1 = np.arange(int(0.45 * SR), dtype=np.float32) / SR
    chime1 = np.sin(2 * np.pi * 1046.5 * t1) * np.exp(-t1 * 12) + 0.8 * np.sin(2 * np.pi * 1567.98 * np.maximum(0, t1 - 0.1)) * np.exp(-np.maximum(0, t1 - 0.1) * 10) * (t1 >= 0.1)
    add_at(sfx, chime1, 16, 0.22)

    # 2. Calendar flip whoosh + soft low thud (frame 58)
    t2 = np.arange(int(0.35 * SR), dtype=np.float32) / SR
    whoosh = rng.normal(0, 1, len(t2)).astype(np.float32)
    whoosh = np.convolve(whoosh, np.ones(24, dtype=np.float32) / 24.0, mode="same")
    whoosh *= np.sin(np.pi * t2 / 0.35) ** 1.5
    thud = np.sin(2 * np.pi * np.linspace(130, 52, len(t2)) * t2) * np.exp(-t2 * 14)
    add_at(sfx, whoosh * 0.22 + thud * 0.30, 58, 0.45)

    # 3. Luxury reveal sparkle arpeggio (frame 114)
    for j, freq in enumerate([523.25, 659.25, 783.99, 1046.5]):
        tj = np.arange(int(0.28 * SR), dtype=np.float32) / SR
        ping = np.sin(2 * np.pi * freq * tj) * np.exp(-tj * 12)
        add_at(sfx, ping, 114 + j * 3, 0.14)

    # 4. Boss purple-rage steam kettle hiss (frame 218)
    t4 = np.arange(int(0.55 * SR), dtype=np.float32) / SR
    steam = rng.normal(0, 1, len(t4)).astype(np.float32)
    steam = steam - np.convolve(steam, np.ones(6, dtype=np.float32) / 6.0, mode="same")
    steam *= np.minimum(t4 / 0.05, 1.0) * np.exp(-t4 * 4.5)
    whistle = np.sin(2 * np.pi * np.linspace(1400, 1850, len(t4)) * t4) * np.exp(-t4 * 5.0) * 0.18
    add_at(sfx, steam * 0.28 + whistle, 218, 0.45)

    # 5. Deep sub-bass "weird turn" hit (frame 250)
    t5 = np.arange(int(0.5 * SR), dtype=np.float32) / SR
    sub = np.sin(2 * np.pi * np.linspace(95, 42, len(t5)) * t5) * np.exp(-t5 * 7.5)
    add_at(sfx, sub, 250, 0.40)

    # 6. Dopamine meter electronic drain down to zero (frames 320-362)
    t6 = np.arange(int(1.35 * SR), dtype=np.float32) / SR
    freq_sweep = np.geomspace(880, 110, len(t6))
    phase = 2 * np.pi * np.cumsum(freq_sweep) / SR
    drain = np.sin(phase) * np.minimum(t6 / 0.08, 1.0) * np.exp(-t6 * 1.6)
    add_at(sfx, drain, 320, 0.16)

    # 7. Subtle treadmill rhythmic hum/steps (frames 374-490)
    for f in range(378, 488, 9):
        ts = np.arange(int(0.08 * SR), dtype=np.float32) / SR
        step_snd = np.sin(2 * np.pi * 140 * ts) * np.exp(-ts * 45)
        add_at(sfx, step_snd, f, 0.12)

    # 8. Soft dissolve whoosh into final payoff (frame 495)
    add_at(sfx, whoosh * 0.18, 495, 0.4)

    return sfx


music = synth_music()
sfx = synth_sfx()

# Voice clearly front & center, music softly ducked underneath, crisp subtle SFX
raw = mix_vo * 0.92 + music * 0.32 + sfx * 0.48
peak = float(np.max(np.abs(raw)))
if peak > 0.95:
    raw = raw * (0.95 / peak)

sf.write(str(raw_mix_path), raw, SR, subtype="PCM_16")

# Broadcast loudness normalization to -14.1 LUFS (exact Ricks Clips spec!)
subprocess.run(
    [
        "ffmpeg", "-y", "-v", "error",
        "-i", str(raw_mix_path),
        "-af", "loudnorm=I=-14.1:TP=-1.5:LRA=8",
        "-ar", str(SR), "-ac", "2",
        str(final_mix_path),
    ],
    check=True,
)
raw_mix_path.unlink(missing_ok=True)
print(f"Created mastered -14.1 LUFS mix -> {final_mix_path} ({TOTAL_FRAMES/FPS:.2f}s)")
