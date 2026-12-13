#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""الخطوة 2: تفريغ الصوت وكتابة ملف الترجمة.

مثال:
    python 2_subtitles.py build/voice.wav

بينتج:
    build/subtitles.srt

محتاج: pip install faster-whisper
"""

import argparse
import math
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent


def fix_console():
    if sys.platform == "win32":
        for stream in (sys.stdout, sys.stderr):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def fmt_time(seconds):
    """بيحوّل الثواني لصيغة الترجمة 00:00:01,250"""
    if seconds < 0:
        seconds = 0
    total_ms = int(round(seconds * 1000))
    hours, total_ms = divmod(total_ms, 3600000)
    minutes, total_ms = divmod(total_ms, 60000)
    secs, millis = divmod(total_ms, 1000)
    return "{0:02d}:{1:02d}:{2:02d},{3:03d}".format(hours, minutes, secs, millis)


def split_cue(start, end, text, max_chars, max_seconds):
    """بيقسم الجملة الطويلة لأجزاء قصيرة تنفع تترى على الشاشة."""
    text = " ".join(text.split())
    if not text:
        return []

    span = max(0.0, end - start)
    parts = 1
    if max_chars > 0:
        parts = max(parts, int(math.ceil(len(text) / float(max_chars))))
    if max_seconds > 0 and span > max_seconds:
        parts = max(parts, int(math.ceil(span / float(max_seconds))))

    if parts <= 1:
        return [(start, end, text)]

    words = text.split(" ")
    if len(words) < parts:
        parts = len(words)
    if parts <= 1:
        return [(start, end, text)]

    target = len(text) / float(parts)
    chunks = []
    current = []
    current_len = 0
    for word in words:
        current.append(word)
        current_len += len(word) + 1
        if current_len >= target and len(chunks) < parts - 1:
            chunks.append(" ".join(current))
            current = []
            current_len = 0
    if current:
        chunks.append(" ".join(current))

    total_chars = sum(len(chunk) for chunk in chunks) or 1
    cues = []
    cursor = start
    for chunk in chunks:
        piece = span * (len(chunk) / float(total_chars))
        cues.append((cursor, min(end, cursor + piece), chunk))
        cursor += piece
    return cues


def write_srt(cues, path):
    lines = []
    for number, (start, end, text) in enumerate(cues, start=1):
        lines.append(str(number))
        lines.append("{0} --> {1}".format(fmt_time(start), fmt_time(end)))
        lines.append(text)
        lines.append("")
    Path(path).write_text("\n".join(lines), encoding="utf-8")


def main():
    fix_console()
    parser = argparse.ArgumentParser(description="تفريغ الصوت وكتابة ترجمة SRT.")
    parser.add_argument("audio", help="ملف الصوت (wav أو mp3)")
    parser.add_argument(
        "--model",
        default="small",
        help="حجم الموديل: tiny أو base أو small أو medium (افتراضي small)",
    )
    parser.add_argument("--language", default="ar", help="لغة الصوت (افتراضي ar)")
    parser.add_argument(
        "--out",
        default=str(SCRIPT_DIR / "build" / "subtitles.srt"),
        help="ملف الترجمة",
    )
    parser.add_argument(
        "--max-chars", type=int, default=42, help="أقصى عدد حروف في السطر"
    )
    parser.add_argument(
        "--max-seconds", type=float, default=6.0, help="أقصى مدة للجملة الواحدة"
    )
    args = parser.parse_args()

    audio = Path(args.audio)
    if not audio.is_file():
        sys.exit("مش لاقي ملف الصوت: " + str(audio))

    try:
        from faster_whisper import WhisperModel
    except ImportError:
        sys.exit("محتاج faster-whisper. سطّبه بالأمر:\n    pip install faster-whisper")

    print("بحمّل موديل {0} (أول مرة بينزّله، استنى شوية) ...".format(args.model))
    model = WhisperModel(args.model, device="cpu", compute_type="int8")

    print("بفرّغ الصوت ...")
    segments, info = model.transcribe(
        str(audio), language=args.language, beam_size=5, vad_filter=True
    )

    cues = []
    for segment in segments:
        text = (segment.text or "").strip()
        if not text:
            continue
        cues.extend(
            split_cue(
                float(segment.start),
                float(segment.end),
                text,
                args.max_chars,
                args.max_seconds,
            )
        )

    if not cues:
        sys.exit("مفيش كلام اتفرّغ. اتأكد إن الصوت فيه كلام واضح.")

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    write_srt(cues, out_path)

    print("اللغة المكتشفة: {0} (ثقة {1:.0%})".format(info.language, info.language_probability))
    print("عدد الجمل: {0}".format(len(cues)))
    print("الترجمة جاهزة: {0}".format(out_path))
    return 0


if __name__ == "__main__":
    sys.exit(main())
