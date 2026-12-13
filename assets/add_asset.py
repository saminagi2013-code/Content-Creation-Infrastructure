#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يضيف ملف جديد لفهرس الأصول assets/INDEX.md.

مثال:
    python assets/add_asset.py images/اعلان-ميزا-1.png --note "صورة إعلان ميزا"

أو لو ضفت ملفات كتير بإيدك وعايز تحدّث الفهرس كله:
    python assets/add_asset.py --scan

بيقرا مقاس الصور ومدة الصوت/الفيديو لو الأدوات موجودة، وبيحفظ الملاحظات
في assets/notes.json عشان متضيعش لما الفهرس يتحدّث.
"""

import argparse
import json
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
INDEX = ROOT / "INDEX.md"
NOTES = ROOT / "notes.json"
FOLDERS = ["images", "covers", "clips", "voices", "fonts"]
SKIP_NAMES = {"README.md", ".gitkeep", "INDEX.md"}
HEADER = "| الملف | الحجم | التفاصيل | ملاحظة |"
SEPARATOR = "|---|---|---|---|"


def fix_console():
    if sys.platform == "win32":
        for stream in (sys.stdout, sys.stderr):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def human_size(size):
    if size < 1024:
        return "{0} بايت".format(size)
    if size < 1024 * 1024:
        return "{0:.0f} كيلوبايت".format(size / 1024.0)
    return "{0:.1f} ميجا".format(size / (1024.0 * 1024.0))


def image_size(path):
    try:
        from PIL import Image

        with Image.open(path) as image:
            return "{0}x{1}".format(image.width, image.height)
    except Exception:
        return ""


def media_duration(path):
    if shutil.which("ffprobe") is None:
        return ""
    try:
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
            timeout=20,
        )
        seconds = float(result.stdout.strip())
        return "{0:.1f} ثانية".format(seconds)
    except Exception:
        return ""


def details_of(path):
    suffix = path.suffix.lower()
    parts = []
    if suffix in (".png", ".jpg", ".jpeg", ".webp"):
        size = image_size(path)
        if size:
            parts.append(size)
        parts.append(suffix.lstrip(".").upper())
    elif suffix in (".mp3", ".wav", ".m4a", ".flac"):
        duration = media_duration(path)
        if duration:
            parts.append(duration)
        parts.append(suffix.lstrip(".").upper())
    elif suffix in (".mp4", ".mov", ".webm", ".mkv"):
        duration = media_duration(path)
        if duration:
            parts.append(duration)
        parts.append(suffix.lstrip(".").upper())
    elif suffix in (".ttf", ".otf"):
        parts.append("خط " + suffix.lstrip(".").upper())
    elif suffix == ".txt":
        parts.append("نص ترخيص")
    else:
        parts.append(suffix.lstrip(".").upper() or "ملف")
    return " · ".join(parts)


def load_notes():
    if NOTES.is_file():
        try:
            return json.loads(NOTES.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


def save_notes(notes):
    NOTES.write_text(
        json.dumps(notes, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def build_rows(notes):
    table = {}
    for folder in FOLDERS:
        directory = ROOT / folder
        rows = []
        if directory.is_dir():
            for path in sorted(directory.iterdir()):
                if not path.is_file() or path.name in SKIP_NAMES:
                    continue
                key = "{0}/{1}".format(folder, path.name)
                rows.append(
                    "| {0} | {1} | {2} | {3} |".format(
                        path.name,
                        human_size(path.stat().st_size),
                        details_of(path),
                        notes.get(key, ""),
                    )
                )
        table[folder] = rows
    return table


def replace_section(text, folder, rows):
    start = "<!-- AUTO:{0} -->".format(folder)
    end = "<!-- /AUTO:{0} -->".format(folder)
    if start not in text or end not in text:
        return None
    head = text.split(start, 1)[0]
    tail = text.split(end, 1)[1]
    if rows:
        body = "\n".join([HEADER, SEPARATOR] + rows)
    else:
        body = "_مفيش ملفات هنا لسه._"
    return head + start + "\n" + body + "\n" + end + tail


def update_index(notes):
    if not INDEX.is_file():
        sys.exit("مش لاقي ملف الفهرس: " + str(INDEX))
    text = INDEX.read_text(encoding="utf-8")
    table = build_rows(notes)
    for folder, rows in table.items():
        replaced = replace_section(text, folder, rows)
        if replaced is None:
            print("تحذير: مفيش علامات AUTO للمجلد " + folder)
            continue
        text = replaced
    INDEX.write_text(text, encoding="utf-8")
    total = sum(len(rows) for rows in table.values())
    print("اتحدّث الفهرس: {0} ملف في {1}".format(total, INDEX))


def main():
    fix_console()
    parser = argparse.ArgumentParser(description="إضافة ملف لفهرس الأصول.")
    parser.add_argument("path", nargs="?", help="مسار الملف زي images/photo.png")
    parser.add_argument("--note", default="", help="ملاحظة تظهر في الفهرس")
    parser.add_argument("--scan", action="store_true", help="يحدّث الفهرس من الموجود على الديسك")
    args = parser.parse_args()

    notes = load_notes()

    if args.path:
        target = (ROOT / args.path) if not Path(args.path).is_absolute() else Path(args.path)
        try:
            relative = target.resolve().relative_to(ROOT)
        except ValueError:
            sys.exit("الملف لازم يكون جوه مجلد assets.")
        if relative.parts[0] not in FOLDERS:
            sys.exit("حط الملف في واحد من المجلدات دي: " + ", ".join(FOLDERS))
        if not target.is_file():
            sys.exit("مش لاقي الملف: " + str(target))
        key = relative.as_posix()
        if args.note:
            notes[key] = args.note
        elif key not in notes:
            notes[key] = "اتضاف في " + datetime.now().strftime("%Y-%m-%d")
        save_notes(notes)
        print("اتسجل: " + key)

    if args.path or args.scan:
        update_index(notes)
    else:
        parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
