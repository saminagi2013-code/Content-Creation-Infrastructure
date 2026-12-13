#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""الخطوة 3: تركيب الصور والصوت والترجمة في فيديو شورت عمودي.

مثال:
    python 3_make_short.py

لو مجلد images فاضي، السكربت بيرسم خلفيات بسيطة لوحده عشان تجرب من غير صور.

محتاج: FFmpeg + Pillow
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

try:
    from PIL import Image, ImageDraw
except ImportError:
    sys.exit("محتاج Pillow. سطّبه بالأمر:\n    pip install pillow")

SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_FONT = "Tahoma" if os.name == "nt" else "Noto Naskh Arabic"
IMAGE_SUFFIXES = (".jpg", ".jpeg", ".png", ".webp", ".bmp")
PALETTE = [
    ((16, 34, 58), (48, 18, 62)),
    ((10, 62, 54), (8, 24, 34)),
    ((70, 32, 12), (28, 14, 20)),
    ((30, 20, 60), (10, 40, 60)),
    ((60, 14, 32), (20, 16, 24)),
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
        sys.exit("\nFFmpeg فشل. راجع الرسالة اللي فوق.")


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
        sys.exit("مش قادر أقرا مدة الصوت: " + str(path))
    return float(result.stdout.strip() or 0)


def cover_crop(source, out_path, width, height):
    """بيحوّل أي صورة لمقاس الفيديو من غير ما تتلخبط أبعادها."""
    image = Image.open(source).convert("RGB")
    scale = max(width / float(image.width), height / float(image.height))
    new_width = max(width, int(round(image.width * scale)))
    new_height = max(height, int(round(image.height * scale)))
    image = image.resize((new_width, new_height), Image.LANCZOS)
    left = (image.width - width) // 2
    top = (image.height - height) // 2
    image = image.crop((left, top, left + width, top + height))
    image.save(out_path, "PNG")


def gradient(out_path, width, height, top_color, bottom_color):
    image = Image.new("RGB", (width, height))
    draw = ImageDraw.Draw(image)
    steps = max(1, height - 1)
    for y in range(height):
        ratio = y / float(steps)
        color = tuple(
            int(round(a + (b - a) * ratio)) for a, b in zip(top_color, bottom_color)
        )
        draw.line([(0, y), (width, y)], fill=color)
    image.save(out_path, "PNG")


def load_scene_durations(scenes_file, audio_seconds, count):
    """مدة كل مشهد: من scenes.json لو موجود، وإلا نقسّم الصوت بالتساوي."""
    durations = []
    if scenes_file.is_file():
        try:
            scenes = json.loads(scenes_file.read_text(encoding="utf-8"))
            durations = [float(scene.get("duration", 0)) for scene in scenes]
        except Exception:
            durations = []
    if len(durations) != count or sum(durations) <= 0:
        each = audio_seconds / float(max(1, count))
        durations = [each] * count
    return durations


def main():
    fix_console()
    parser = argparse.ArgumentParser(description="تركيب شورت من صور وصوت وترجمة.")
    parser.add_argument(
        "--audio", default=str(SCRIPT_DIR / "build" / "voice.wav"), help="ملف الصوت"
    )
    parser.add_argument(
        "--scenes", default=str(SCRIPT_DIR / "build" / "scenes.json"), help="ملف المشاهد"
    )
    parser.add_argument(
        "--srt", default=str(SCRIPT_DIR / "build" / "subtitles.srt"), help="ملف الترجمة"
    )
    parser.add_argument("--images", default=str(SCRIPT_DIR / "images"), help="مجلد الصور")
    parser.add_argument(
        "--out",
        default=str(SCRIPT_DIR / "build" / "short.mp4"),
        help="ملف الفيديو الناتج",
    )
    parser.add_argument("--size", default="1080x1920", help="مقاس الفيديو")
    parser.add_argument("--fps", type=int, default=30, help="عدد الإطارات في الثانية")
    parser.add_argument("--font-name", default=DEFAULT_FONT, help="اسم الخط للترجمة")
    parser.add_argument(
        "--fonts-dir", default=None, help="مجلد فيه ملفات خط لو الخط مش مسطّب في النظام"
    )
    parser.add_argument("--no-subs", action="store_true", help="فيديو من غير ترجمة")
    parser.add_argument("--dry-run", action="store_true", help="يطبع الأوامر بس")
    args = parser.parse_args()

    if shutil.which("ffmpeg") is None:
        sys.exit("محتاج FFmpeg. نزّله بالأمر: winget install --id Gyan.FFmpeg -e")

    try:
        width, height = [int(part) for part in args.size.lower().split("x")]
    except Exception:
        sys.exit("المقاس لازم يكون زي 1080x1920")

    audio = Path(args.audio)
    if not audio.is_file():
        sys.exit(
            "مش لاقي الصوت: {0}\nشغّل الخطوة الأولى الأول:\n"
            "    python 1_tts.py example_script.txt".format(audio)
        )

    out_path = Path(args.out).resolve()
    build = out_path.parent
    build.mkdir(parents=True, exist_ok=True)
    frames_dir = build / "frames"
    frames_dir.mkdir(exist_ok=True)

    total_audio = audio_duration(audio)
    images = []
    image_dir = Path(args.images)
    if image_dir.is_dir():
        images = sorted(
            path
            for path in image_dir.iterdir()
            if path.suffix.lower() in IMAGE_SUFFIXES
        )

    scenes_file = Path(args.scenes)
    scene_count = 0
    if scenes_file.is_file():
        try:
            scene_count = len(json.loads(scenes_file.read_text(encoding="utf-8")))
        except Exception:
            scene_count = 0
    if scene_count <= 0:
        scene_count = len(images) or 5

    durations = load_scene_durations(scenes_file, total_audio, scene_count)
    print("عدد المشاهد: {0}".format(scene_count))
    print("طول الصوت: {0} ثانية".format(round(total_audio, 1)))
    if images:
        print("صور من المجلد: {0}".format(image_dir))
    else:
        print("مفيش صور في {0}، هرسم خلفيات بسيطة لوحدي.".format(image_dir))

    frame_paths = []
    for index in range(scene_count):
        frame_path = frames_dir / ("frame_{0:02d}.png".format(index + 1))
        if args.dry_run:
            frame_paths.append(frame_path)
            continue
        if images:
            cover_crop(images[index % len(images)], frame_path, width, height)
        else:
            top_color, bottom_color = PALETTE[index % len(PALETTE)]
            gradient(frame_path, width, height, top_color, bottom_color)
        frame_paths.append(frame_path)

    concat_lines = []
    for frame_path, duration in zip(frame_paths, durations):
        concat_lines.append(
            "file '{0}'".format(frame_path.relative_to(build).as_posix())
        )
        concat_lines.append("duration {0:.3f}".format(max(0.5, duration)))
    concat_lines.append(
        "file '{0}'".format(frame_paths[-1].relative_to(build).as_posix())
    )
    (build / "images.txt").write_text("\n".join(concat_lines) + "\n", encoding="utf-8")

    filters = []
    if not args.no_subs:
        srt = Path(args.srt)
        if not srt.is_file():
            sys.exit(
                "مش لاقي الترجمة: {0}\nشغّل الخطوة التانية الأول:\n"
                "    python 2_subtitles.py {1}\n"
                "أو اشتغل من غير ترجمة بـ --no-subs".format(srt, args.audio)
            )
        shutil.copyfile(srt, build / "subs.srt")
        style = (
            "FontName={font},FontSize={size},PrimaryColour=&H00FFFFFF,"
            "OutlineColour=&H00000000,BorderStyle=1,Outline=2,Shadow=0,"
            "Alignment=2,MarginV={margin}"
        ).format(
            font=args.font_name,
            size=20 if height >= width else 16,
            margin=70 if height >= width else 45,
        )
        subtitle_filter = "subtitles=subs.srt"
        if args.fonts_dir:
            fonts_dir = Path(args.fonts_dir).resolve()
            if not fonts_dir.is_dir():
                sys.exit("مجلد الخطوط مش موجود: " + str(fonts_dir))
            try:
                relative = os.path.relpath(str(fonts_dir), str(build.resolve()))
                if ":" in relative:
                    relative = str(fonts_dir)
                subtitle_filter += ":fontsdir=" + relative.replace("\\", "/")
            except ValueError:
                pass
        subtitle_filter += ":force_style='" + style + "'"
        filters.append(subtitle_filter)
    filters.append("format=yuv420p")

    run(
        [
            "ffmpeg",
            "-y",
            "-v",
            "warning",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            "images.txt",
            "-i",
            str(audio.resolve()),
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
            "-shortest",
            str(out_path),
        ],
        cwd=build,
        dry_run=args.dry_run,
    )

    if args.dry_run:
        print("\n(تجربة بدون تنفيذ. شيل --dry-run عشان يشتغل فعلاً.)")
        return 0

    size_mb = out_path.stat().st_size / (1024.0 * 1024.0)
    print("\nالفيديو جاهز: {0}".format(out_path))
    print("الحجم: {0} ميجا".format(round(size_mb, 1)))
    print("الطول: {0} ثانية".format(round(audio_duration(out_path), 1)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
