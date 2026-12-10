#!/usr/bin/env python3
"""
Local word-level timestamp & caption aligner powered by faster-whisper.

Outputs a Remotion-friendly JSON structure containing:
  - duration: total audio duration (seconds)
  - text: full transcript
  - words: [{ word, start, end, startFrame, endFrame, probability }]
  - segments: [{ text, start, end, words: [...] }]

Examples:
  .venv/bin/python scripts/align_captions.py --audio projects/demo/audio/vo.mp3 --out projects/demo/audio/captions.json
  .venv/bin/python scripts/align_captions.py --audio vo.wav --out captions.json --fps 30 --model base
"""

import argparse
import json
import subprocess
from pathlib import Path

import numpy as np


def decode_audio_ffmpeg(audio_path: Path, sample_rate: int = 16000) -> np.ndarray:
    """Decode any audio/video file to 16kHz mono float32 PCM via ffmpeg (avoids PyAV version issues)."""
    cmd = [
        "ffmpeg",
        "-nostdin",
        "-threads",
        "0",
        "-i",
        str(audio_path),
        "-f",
        "s16le",
        "-ac",
        "1",
        "-acodec",
        "pcm_s16le",
        "-ar",
        str(sample_rate),
        "-",
    ]
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
    return np.frombuffer(proc.stdout, np.int16).astype(np.float32) / 32768.0


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract word-level timestamps from voiceover audio.")
    parser.add_argument("--audio", type=Path, required=True, help="Input audio file (.mp3, .wav, .m4a)")
    parser.add_argument("--out", type=Path, required=True, help="Output JSON path")
    parser.add_argument("--model", type=str, default="base", help="Whisper model size (tiny, base, small, medium)")
    parser.add_argument("--fps", type=int, default=30, help="Target video FPS for frame indices")
    parser.add_argument("--language", type=str, default=None, help="Optional ISO language code (e.g., en)")

    args = parser.parse_args()
    if not args.audio.exists():
        parser.error(f"Audio file not found: {args.audio}")

    from faster_whisper import WhisperModel

    audio_np = decode_audio_ffmpeg(args.audio, sample_rate=16000)
    model = WhisperModel(args.model, device="cpu", compute_type="int8")
    segments_iter, info = model.transcribe(
        audio_np,
        language=args.language,
        word_timestamps=True,
        vad_filter=True,
    )

    all_words = []
    segments_out = []
    full_text_parts = []

    for seg in segments_iter:
        seg_text = seg.text.strip()
        full_text_parts.append(seg_text)
        seg_words = []
        if seg.words:
            for w in seg.words:
                word_entry = {
                    "word": w.word.strip(),
                    "start": round(float(w.start), 3),
                    "end": round(float(w.end), 3),
                    "startFrame": int(round(float(w.start) * args.fps)),
                    "endFrame": int(round(float(w.end) * args.fps)),
                    "probability": round(float(w.probability), 3),
                }
                if word_entry["word"]:
                    seg_words.append(word_entry)
                    all_words.append(word_entry)

        segments_out.append(
            {
                "text": seg_text,
                "start": round(float(seg.start), 3),
                "end": round(float(seg.end), 3),
                "startFrame": int(round(float(seg.start) * args.fps)),
                "endFrame": int(round(float(seg.end) * args.fps)),
                "words": seg_words,
            }
        )

    payload = {
        "language": info.language,
        "duration": round(float(info.duration), 3),
        "fps": args.fps,
        "totalFrames": int(round(float(info.duration) * args.fps)),
        "text": " ".join(full_text_parts).strip(),
        "words": all_words,
        "segments": segments_out,
    }

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(
        f"Aligned {len(all_words)} words across {payload['duration']}s "
        f"({payload['totalFrames']} frames @ {args.fps}fps) -> {args.out}"
    )


if __name__ == "__main__":
    main()
