#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""الخطوة 1: تحويل النص إلى صوت.

كل سطر في ملف النص = مشهد واحد، والمشهد بياخد صورة واحدة في الفيديو.

مثال:
    python 1_tts.py example_script.txt

بينتج في مجلد build:
    voice.wav      الصوت الكامل
    scene_01.wav   صوت كل مشهد لوحده
    scenes.json    المشاهد ومدة كل واحد
"""

import argparse
import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_VOICES = {"piper": "ar_JO-kareem-medium", "edge": "ar-EG-SalmaNeural"}


def fix_console():
    if sys.platform == "win32":
        for stream in (sys.stdout, sys.stderr):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def run(cmd, cwd=None, dry_run=False):
    """بيشغّل أمر، ولو فشل بيوقف السكربت برسالة مفهومة."""
    shown = " ".join(str(part) for part in cmd)
    print(">> " + shown)
    if dry_run:
        return
    result = subprocess.run([str(part) for part in cmd], cwd=cwd)
    if result.returncode != 0:
        sys.exit("\nالأمر اللي فوق فشل. راجع الرسالة اللي طلعت منه واعد المحاولة.")


def has_module(name):
    try:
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
        sys.exit("مش قادر أقرا مدة الملف الصوتي: " + str(path))
    return float(result.stdout.strip() or 0)


def read_scenes(text_file):
    path = Path(text_file)
    if not path.is_file():
        sys.exit("مش لاقي ملف النص: " + str(text_file))
    scenes = []
    for raw in path.read_text(encoding="utf-8-sig").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        scenes.append(line)
    if not scenes:
        sys.exit("ملف النص فاضي. اكتب سطر لكل مشهد.")
    return scenes


def synth_piper(text, out_path, voice, voice_dir, dry_run):
    cmd = [sys.executable, "-m", "piper_tts", "-m", voice]
    if voice_dir:
        cmd += ["--data-dir", str(voice_dir)]
    cmd += ["-f", str(out_path), "--", text]
    run(cmd, dry_run=dry_run)


def synth_edge(text, out_path, voice, dry_run):
    cmd = [
        sys.executable,
        "-m",
        "edge_tts",
        "--voice",
        voice,
        "--text",
        text,
        "--write-media",
        str(out_path),
    ]
    run(cmd, dry_run=dry_run)


def main():
    fix_console()
    parser = argparse.ArgumentParser(description="تحويل نص لمشاهد صوتية.")
    parser.add_argument("text_file", help="ملف النص، سطر لكل مشهد")
    parser.add_argument(
        "--engine",
        choices=["piper", "edge"],
        default="piper",
        help="piper أوفلاين (افتراضي) أو edge محتاج إنترنت",
    )
    parser.add_argument("--voice", default=None, help="اسم الصوت")
    parser.add_argument(
        "--voice-dir",
        default=str(SCRIPT_DIR / "voices"),
        help="مجلد موديلات Piper (افتراضي voices جنب السكربت)",
    )
    parser.add_argument(
        "--out",
        default=str(SCRIPT_DIR / "build"),
        help="مجلد النواتج (افتراضي build جنب السكربت)",
    )
    parser.add_argument("--dry-run", action="store_true", help="يطبع الأوامر بس")
    args = parser.parse_args()

    if shutil.which("ffmpeg") is None:
        sys.exit("محتاج FFmpeg. نزّله بالأمر: winget install --id Gyan.FFmpeg -e")

    voice = args.voice or DEFAULT_VOICES[args.engine]
    scenes = read_scenes(args.text_file)
    build = Path(args.out)
    build.mkdir(parents=True, exist_ok=True)

    if args.engine == "piper":
        if not has_module("piper_tts"):
            sys.exit(
                "محتاج Piper. سطّبه بالأمر:\n    pip install piper-tts\n"
                "ولو عايز تجرب من غير تسطيب استخدم: --engine edge"
            )
        model_file = Path(args.voice_dir) / (voice + ".onnx")
        if not model_file.is_file() and not args.dry_run:
            sys.exit(
                "مش لاقي موديل الصوت: {0}\nنزّله مرة واحدة بالأمر:\n"
                "    python -m piper_tts.download_voices {1} --data-dir {2}".format(
                    model_file, voice, args.voice_dir
                )
            )
    else:
        if not has_module("edge_tts"):
            sys.exit("محتاج edge-tts. سطّبه بالأمر:\n    pip install edge-tts")

    print("عدد المشاهد: {0}".format(len(scenes)))
    print("المحرك: {0}   الصوت: {1}".format(args.engine, voice))

    concat_lines = []
    result_scenes = []

    for index, text in enumerate(scenes, start=1):
        raw_suffix = ".wav" if args.engine == "piper" else ".mp3"
        raw_path = build / ("raw_{0:02d}{1}".format(index, raw_suffix))
        scene_path = build / ("scene_{0:02d}.wav".format(index))

        if args.engine == "piper":
            synth_piper(text, raw_path, voice, args.voice_dir, args.dry_run)
        else:
            synth_edge(text, raw_path, voice, args.dry_run)

        # نوحّد كل المقاطع على نفس الصيغة عشان الدمج يبقى سليم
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
                str(scene_path),
            ],
            dry_run=args.dry_run,
        )

        duration = 0.0 if args.dry_run else audio_duration(scene_path)
        concat_lines.append("file '{0}'".format(scene_path.name))
        result_scenes.append(
            {
                "index": index,
                "text": text,
                "audio": scene_path.name,
                "duration": round(duration, 3),
            }
        )
        print("  مشهد {0}: {1} ثانية".format(index, round(duration, 1)))

    concat_file = build / "concat.txt"
    concat_file.write_text("\n".join(concat_lines) + "\n", encoding="utf-8")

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
            "concat.txt",
            "-c:a",
            "pcm_s16le",
            "voice.wav",
        ],
        cwd=build,
        dry_run=args.dry_run,
    )

    (build / "scenes.json").write_text(
        json.dumps(result_scenes, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    if args.dry_run:
        print("\n(تجربة بدون تنفيذ. شيل --dry-run عشان يشتغل فعلاً.)")
        return 0

    total = audio_duration(build / "voice.wav")
    print("\nالصوت جاهز: {0}".format(build / "voice.wav"))
    print("الطول الكلي: {0} ثانية".format(round(total, 1)))
    if total > 35:
        print("تنبيه: الطول فوق 35 ثانية. الشورت الأحسن من 20 لـ 35 ثانية.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
