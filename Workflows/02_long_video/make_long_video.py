#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""فيديو طويل (أفقي 1920x1080) من سكريبت مقسّم أقسام.

مثال:
    python make_long_video.py example_sections.txt

كل قسم بيبدأ بسطر عنوان، وبعده نص القسم:

    ## مقدمة
    نص المقدمة هنا.

    ## الفكرة الأولى
    نص الفكرة الأولى هنا.

بينتج:
    build/long.mp4        الفيديو
    build/subtitles.srt   الترجمة (لو faster-whisper مسطّب)

محتاج: FFmpeg + Pillow + piper-tts أو edge-tts
"""

import argparse
import math
import os
import shutil
import subprocess
import sys
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont, features
except ImportError:
    sys.exit("محتاج Pillow. سطّبه بالأمر:\n    pip install pillow")

try:
    import arabic_reshaper
    from bidi.algorithm import get_display
except ImportError:
    arabic_reshaper = None
    get_display = None

try:
    HAS_RAQM = features.check("raqm")
except Exception:
    HAS_RAQM = False

SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_VOICES = {"piper": "ar_JO-kareem-medium", "edge": "ar-EG-SalmaNeural"}
PALETTE = [
    ((18, 30, 52), (52, 20, 60)),
    ((10, 58, 50), (8, 22, 32)),
    ((64, 30, 12), (26, 14, 18)),
    ((28, 20, 56), (10, 38, 56)),
]


def fix_console():
    if sys.platform == "win32":
        for stream in (sys.stdout, sys.stderr):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def run(cmd, cwd=None, dry_run=False):
    print(">> " + " ".join(str(part) for part in cmd))
    if dry_run:
        return
    result = subprocess.run([str(part) for part in cmd], cwd=cwd)
    if result.returncode != 0:
        sys.exit("\nالأمر اللي فوق فشل. راجع الرسالة اللي طلعت منه.")


def has_module(name):
    try:
        import importlib.util

        return importlib.util.find_spec(name) is not None
    except Exception:
        return False


def audio_duration(path):
    result = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=nw=1:nk=1",
            str(path),
        ],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        sys.exit("مش قادر أقرا مدة الملف: " + str(path))
    return float(result.stdout.strip() or 0)


def parse_sections(path):
    if not Path(path).is_file():
        sys.exit("مش لاقي ملف السكريبت: " + str(path))
    raw_sections = []
    current = None
    for raw in Path(path).read_text(encoding="utf-8-sig").splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("#"):
            current = {"title": line.lstrip("#").strip(), "lines": []}
            raw_sections.append(current)
        else:
            if current is None:
                current = {"title": "", "lines": []}
                raw_sections.append(current)
            current["lines"].append(line)
    sections = []
    for section in raw_sections:
        text = " ".join(section["lines"]).strip()
        if text:
            sections.append({"title": section["title"], "text": text})
    if not sections:
        sys.exit("ملف السكريبت فاضي. اكتب عنوان قسم وبعده النص.")
    return sections


def shape(text):
    """بيعالج الحروف العربية عشان تتكتب متصلة وبالترتيب الصح."""
    if arabic_reshaper is None or get_display is None:
        return text
    try:
        return get_display(arabic_reshaper.reshape(text))
    except Exception:
        return text


def find_font(size):
    folder = Path(__file__).resolve().parents[2] / "assets" / "fonts"
    candidates = []
    if folder.is_dir():
        candidates += sorted(
            path for path in folder.iterdir() if path.suffix.lower() in (".ttf", ".otf")
        )
    if os.name == "nt":
        candidates += [
            Path("C:/Windows/Fonts/tahoma.ttf"),
            Path("C:/Windows/Fonts/arial.ttf"),
        ]
    else:
        candidates += [
            Path("/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf"),
            Path("/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf"),
            Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
        ]
    for candidate in candidates:
        if candidate.is_file():
            try:
                return ImageFont.truetype(str(candidate), size)
            except Exception:
                continue
    return ImageFont.load_default()


def text_width(draw, text, font):
    """عرض النص بالمقاس الحقيقي، مع مراعاة اتجاه العربي."""
    if HAS_RAQM:
        return draw.textlength(text, font=font, direction="rtl", language="ar")
    return draw.textlength(shape(text), font=font)


def arabic_text(draw, xy, text, font, fill, anchor=None):
    """بيكتب نص عربي متصل وبالترتيب الصح."""
    if HAS_RAQM:
        draw.text(
            xy,
            text,
            font=font,
            fill=fill,
            anchor=anchor,
            direction="rtl",
            language="ar",
        )
    else:
        draw.text(xy, shape(text), font=font, fill=fill, anchor=anchor)


def wrap_text(draw, text, font, max_width):
    words = text.split()
    lines = []
    current = ""
    for word in words:
        trial = (current + " " + word).strip()
        if text_width(draw, trial, font) <= max_width or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def section_card(out_path, width, height, title, index):
    top_color, bottom_color = PALETTE[index % len(PALETTE)]
    image = Image.new("RGB", (width, height))
    draw = ImageDraw.Draw(image)
    steps = max(1, height - 1)
    for y in range(height):
        ratio = y / float(steps)
        color = tuple(
            int(round(a + (b - a) * ratio)) for a, b in zip(top_color, bottom_color)
        )
        draw.line([(0, y), (width, y)], fill=color)

    if title:
        font = find_font(max(28, height // 13))
        lines = wrap_text(draw, title, font, int(width * 0.8))
        line_height = int(font.size * 1.5)
        start_y = height // 2 - (len(lines) * line_height) // 2
        for position, line in enumerate(lines):
            arabic_text(
                draw,
                (width // 2, start_y + position * line_height),
                line,
                font,
                (255, 255, 255),
                anchor="mm",
            )
    image.save(out_path, "PNG")


def cover_crop(source, out_path, width, height):
    image = Image.open(source).convert("RGB")
    scale = max(width / float(image.width), height / float(image.height))
    image = image.resize(
        (
            max(width, int(round(image.width * scale))),
            max(height, int(round(image.height * scale))),
        ),
        Image.LANCZOS,
    )
    left = (image.width - width) // 2
    top = (image.height - height) // 2
    image.crop((left, top, left + width, top + height)).save(out_path, "PNG")


def fmt_time(seconds):
    if seconds < 0:
        seconds = 0
    total_ms = int(round(seconds * 1000))
    hours, total_ms = divmod(total_ms, 3600000)
    minutes, total_ms = divmod(total_ms, 60000)
    secs, millis = divmod(total_ms, 1000)
    return "{0:02d}:{1:02d}:{2:02d},{3:03d}".format(hours, minutes, secs, millis)


def split_cue(start, end, text, max_chars, max_seconds):
    text = " ".join(text.split())
    if not text:
        return []
    span = max(0.0, end - start)
    parts = 1
    if max_chars > 0:
        parts = max(parts, int(math.ceil(len(text) / float(max_chars))))
    if max_seconds > 0 and span > max_seconds:
        parts = max(parts, int(math.ceil(span / float(max_seconds))))
    words = text.split(" ")
    parts = min(parts, len(words))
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


def make_subtitles(audio, srt_path, model_name):
    from faster_whisper import WhisperModel

    print("بفرّغ الصوت للترجمة بموديل {0} ...".format(model_name))
    model = WhisperModel(model_name, device="cpu", compute_type="int8")
    segments, _ = model.transcribe(
        str(audio), language="ar", beam_size=5, vad_filter=True
    )
    cues = []
    for segment in segments:
        text = (segment.text or "").strip()
        if text:
            cues.extend(
                split_cue(float(segment.start), float(segment.end), text, 46, 6.0)
            )
    if cues:
        write_srt(cues, srt_path)
    return len(cues)


def main():
    fix_console()
    parser = argparse.ArgumentParser(description="فيديو طويل من سكريبت أقسام.")
    parser.add_argument("sections_file", help="ملف السكريبت")
    parser.add_argument("--engine", choices=["piper", "edge"], default="piper")
    parser.add_argument("--voice", default=None, help="اسم الصوت")
    parser.add_argument(
        "--voice-dir", default=str(SCRIPT_DIR.parent / "01_short_30s" / "voices")
    )
    parser.add_argument(
        "--images", default=str(SCRIPT_DIR / "images"), help="مجلد صور اختياري"
    )
    parser.add_argument("--out", default=str(SCRIPT_DIR / "build" / "long.mp4"))
    parser.add_argument("--size", default="1920x1080")
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--font-name", default="Tahoma" if os.name == "nt" else "Noto Naskh Arabic")
    parser.add_argument(
        "--subs-model", default="small", help="موديل التفريغ (افتراضي small)"
    )
    parser.add_argument("--burn-subs", action="store_true", help="يحرق الترجمة على الفيديو")
    parser.add_argument("--no-subs", action="store_true", help="من غير ترجمة")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    if shutil.which("ffmpeg") is None:
        sys.exit("محتاج FFmpeg. نزّله بالأمر: winget install --id Gyan.FFmpeg -e")

    try:
        width, height = [int(part) for part in args.size.lower().split("x")]
    except Exception:
        sys.exit("المقاس لازم يكون زي 1920x1080")

    voice = args.voice or DEFAULT_VOICES[args.engine]
    sections = parse_sections(args.sections_file)
    out_path = Path(args.out).resolve()
    build = out_path.parent
    audio_dir = build / "audio"
    frames_dir = build / "frames"
    audio_dir.mkdir(parents=True, exist_ok=True)
    frames_dir.mkdir(parents=True, exist_ok=True)

    if args.engine == "piper":
        if not has_module("piper_tts"):
            sys.exit("محتاج Piper:\n    pip install piper-tts")
        model_file = Path(args.voice_dir) / (voice + ".onnx")
        if not model_file.is_file() and not args.dry_run:
            sys.exit(
                "مش لاقي موديل الصوت: {0}\nنزّله بالأمر:\n"
                "    python -m piper_tts.download_voices {1} --data-dir {2}".format(
                    model_file, voice, args.voice_dir
                )
            )
    elif not has_module("edge_tts"):
        sys.exit("محتاج edge-tts:\n    pip install edge-tts")

    images = []
    if Path(args.images).is_dir():
        images = sorted(
            path
            for path in Path(args.images).iterdir()
            if path.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp", ".bmp")
        )

    print("عدد الأقسام: {0}".format(len(sections)))
    concat_audio = []
    concat_frames = []
    total = 0.0

    for index, section in enumerate(sections, start=1):
        raw_suffix = ".wav" if args.engine == "piper" else ".mp3"
        raw_path = audio_dir / ("raw_{0:02d}{1}".format(index, raw_suffix))
        wav_path = audio_dir / ("sec_{0:02d}.wav".format(index))

        if args.engine == "piper":
            cmd = [sys.executable, "-m", "piper_tts", "-m", voice]
            if args.voice_dir:
                cmd += ["--data-dir", args.voice_dir]
            cmd += ["-f", str(raw_path), "--", section["text"]]
            run(cmd, dry_run=args.dry_run)
        else:
            run(
                [
                    sys.executable,
                    "-m",
                    "edge_tts",
                    "--voice",
                    voice,
                    "--text",
                    section["text"],
                    "--write-media",
                    str(raw_path),
                ],
                dry_run=args.dry_run,
            )

        run(
            [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-i",
                str(raw_path),
                "-ar",
                "44100",
                "-ac",
                "1",
                "-c:a",
                "pcm_s16le",
                str(wav_path),
            ],
            dry_run=args.dry_run,
        )

        frame_path = frames_dir / ("frame_{0:02d}.png".format(index))
        if not args.dry_run:
            if images:
                cover_crop(images[(index - 1) % len(images)], frame_path, width, height)
            else:
                section_card(frame_path, width, height, section["title"], index)

        duration = 0.0 if args.dry_run else audio_duration(wav_path)
        total += duration
        concat_audio.append("file 'audio/{0}'".format(wav_path.name))
        concat_frames.append(
            ("frames/{0}".format(frame_path.name), max(0.5, duration))
        )
        print(
            "  قسم {0}: {1} ثانية  ({2})".format(
                index, round(duration, 1), section["title"] or "بدون عنوان"
            )
        )

    (build / "audio.txt").write_text("\n".join(concat_audio) + "\n", encoding="utf-8")

    frame_lines = []
    for name, duration in concat_frames:
        frame_lines.append("file '{0}'".format(name))
        frame_lines.append("duration {0:.3f}".format(duration))
    frame_lines.append("file '{0}'".format(concat_frames[-1][0]))
    (build / "frames.txt").write_text("\n".join(frame_lines) + "\n", encoding="utf-8")

    run(
        [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            "audio.txt",
            "-c:a",
            "pcm_s16le",
            "voice.wav",
        ],
        cwd=build,
        dry_run=args.dry_run,
    )

    srt_path = build / "subtitles.srt"
    has_srt = False
    if not args.no_subs:
        if has_module("faster_whisper") and not args.dry_run:
            cues = make_subtitles(build / "voice.wav", srt_path, args.subs_model)
            has_srt = cues > 0
            print("عدد جمل الترجمة: {0}".format(cues))
        elif args.dry_run:
            has_srt = True
        else:
            print("مفيش faster-whisper، هنطلع الفيديو من غير ترجمة.")

    filters = []
    if has_srt and args.burn_subs:
        style = (
            "FontName={font},FontSize=16,PrimaryColour=&H00FFFFFF,"
            "OutlineColour=&H00000000,BorderStyle=1,Outline=2,Shadow=0,"
            "Alignment=2,MarginV=45"
        ).format(font=args.font_name)
        filters.append("subtitles=subtitles.srt:force_style='" + style + "'")
    filters.append("format=yuv420p")

    cmd = [
        "ffmpeg",
        "-y",
        "-v",
        "warning",
        "-f",
        "concat",
        "-safe",
        "0",
        "-i",
        "frames.txt",
        "-i",
        "voice.wav",
    ]
    if has_srt and not args.burn_subs:
        cmd += ["-i", "subtitles.srt"]
    cmd += [
        "-vf",
        ",".join(filters),
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "20",
        "-r",
        str(args.fps),
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-b:a",
        "160k",
    ]
    if has_srt and not args.burn_subs:
        cmd += ["-c:s", "mov_text", "-metadata:s:s:0", "language=ara"]
    cmd += ["-shortest", str(out_path)]
    run(cmd, cwd=build, dry_run=args.dry_run)

    if args.dry_run:
        print("\n(تجربة بدون تنفيذ. شيل --dry-run عشان يشتغل فعلاً.)")
        return 0

    print("\nالفيديو جاهز: {0}".format(out_path))
    print("الطول: {0} ثانية".format(round(audio_duration(out_path), 1)))
    print("الحجم: {0} ميجا".format(round(out_path.stat().st_size / 1048576.0, 1)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
