#!/usr/bin/env python3
"""
Local TTS narration generator for AI 3D Video Studio.

Supports two free engines:
  1. edge-tts (default) - Fast Microsoft Neural voices, zero model download.
  2. kokoro             - 100% offline local neural TTS (Kokoro-82M via kokoro-onnx or kokoro).

Examples:
  .venv/bin/python scripts/tts_generate.py --text "Hello world" --out projects/demo/audio/vo.mp3
  .venv/bin/python scripts/tts_generate.py --engine edge --voice en-US-AndrewNeural --file script.txt --out vo.mp3
  .venv/bin/python scripts/tts_generate.py --engine kokoro --voice am_michael --file script.txt --out vo.wav
"""

import argparse
import asyncio
import os
import sys
from pathlib import Path


async def generate_edge(text: str, voice: str, rate: str, pitch: str, out_path: Path) -> None:
    import edge_tts

    communicate = edge_tts.Communicate(text=text, voice=voice, rate=rate, pitch=pitch)
    await communicate.save(str(out_path))


def generate_kokoro(text: str, voice: str, speed: float, lang: str, out_path: Path) -> None:
    import soundfile as sf

    # Try kokoro-onnx first (lightweight ONNX runtime, auto-caches models in models_cache/)
    try:
        from kokoro_onnx import Kokoro
        import urllib.request

        cache_dir = Path(__file__).resolve().parent.parent / "models_cache" / "kokoro"
        cache_dir.mkdir(parents=True, exist_ok=True)
        model_path = cache_dir / "kokoro-v1.0.onnx"
        voices_path = cache_dir / "voices-v1.0.bin"

        base_url = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0"
        for fname, fpath in [("kokoro-v1.0.onnx", model_path), ("voices-v1.0.bin", voices_path)]:
            if not fpath.exists():
                print(f"Downloading Kokoro asset {fname} -> {fpath}...", file=sys.stderr)
                urllib.request.urlretrieve(f"{base_url}/{fname}", str(fpath))

        kokoro = Kokoro(str(model_path), str(voices_path))
        samples, sample_rate = kokoro.create(text, voice=voice, speed=speed, lang=lang)
        sf.write(str(out_path), samples, sample_rate)
        return
    except ImportError:
        pass

    # Fallback to PyTorch `kokoro` package if installed
    try:
        from kokoro import KPipeline
        import numpy as np

        lang_code = "a" if lang.startswith("en-us") else ("b" if lang.startswith("en-gb") else "a")
        pipeline = KPipeline(lang_code=lang_code)
        chunks = [audio for _, _, audio in pipeline(text, voice=voice, speed=speed)]
        audio = np.concatenate(chunks)
        sf.write(str(out_path), audio, 24000)
        return
    except ImportError as exc:
        raise RuntimeError(
            "Neither `kokoro-onnx` nor `kokoro` is installed in .venv. "
            "Install with: uv pip install kokoro-onnx soundfile"
        ) from exc


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate local voiceover narration.")
    parser.add_argument("--engine", choices=["edge", "kokoro"], default="edge", help="TTS engine")
    parser.add_argument("--text", type=str, help="Inline narration text")
    parser.add_argument("--file", type=Path, help="Path to plain-text script file")
    parser.add_argument("--out", type=Path, required=True, help="Output audio path (.mp3 or .wav)")
    parser.add_argument(
        "--voice",
        type=str,
        default=None,
        help="Voice name (edge default: en-US-AndrewNeural; kokoro default: am_michael)",
    )
    parser.add_argument("--rate", type=str, default="+0%", help="Edge TTS speaking rate (e.g., +8%%)")
    parser.add_argument("--pitch", type=str, default="+0Hz", help="Edge TTS pitch shift (e.g., -2Hz)")
    parser.add_argument("--speed", type=float, default=1.0, help="Kokoro speaking speed multiplier")
    parser.add_argument("--lang", type=str, default="en-us", help="Kokoro language code (default: en-us)")

    args = parser.parse_args()

    if not args.text and not args.file:
        parser.error("Provide either --text or --file")

    text = args.text if args.text else args.file.read_text(encoding="utf-8").strip()
    if not text:
        parser.error("Input text is empty")

    args.out.parent.mkdir(parents=True, exist_ok=True)

    if args.engine == "edge":
        voice = args.voice or "en-US-AndrewNeural"
        asyncio.run(generate_edge(text, voice=voice, rate=args.rate, pitch=args.pitch, out_path=args.out))
    else:
        voice = args.voice or "am_michael"
        generate_kokoro(text, voice=voice, speed=args.speed, lang=args.lang, out_path=args.out)

    size_kb = os.path.getsize(args.out) / 1024
    print(f"Generated voiceover ({args.engine}, voice={voice}): {args.out} ({size_kb:.1f} KB)")


if __name__ == "__main__":
    main()
