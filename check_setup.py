#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يفحص إن الأدوات اللي السكربتات محتاجاها موجودة على جهازك.

شغّله كده:
    python check_setup.py

كل سطر بيبدأ بـ [OK] يعني تمام، أو [--] يعني ناقص ومعاه الأمر اللي تسطّبه بيه.
"""

import importlib.util
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def fix_console():
    """بيخلي الطباعة العربي تطلع مظبوطة على ويندوز."""
    if sys.platform == "win32":
        for stream in (sys.stdout, sys.stderr):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def line(ok, name, extra=""):
    mark = "[OK]" if ok else "[--]"
    extra = ("  " + extra) if extra else ""
    print("{0} {1}{2}".format(mark, name, extra))


def check_program(binary, hint):
    path = shutil.which(binary)
    if not path:
        line(False, binary, hint)
        return False
    first = ""
    try:
        result = subprocess.run(
            [binary, "-version"], capture_output=True, text=True, timeout=20
        )
        text = (result.stdout or "") + (result.stderr or "")
        if text.strip():
            first = text.splitlines()[0][:90]
    except Exception:
        first = path
    line(True, binary, first)
    return True


def check_module(module, pip_name, needed=True):
    try:
        found = importlib.util.find_spec(module) is not None
    except Exception:
        found = False
    if found:
        line(True, module)
    elif needed:
        line(False, module, "سطّبه بالأمر: pip install " + pip_name)
    else:
        line(False, module, "اختياري، لو محتاجه: pip install " + pip_name)
    return found


def check_ollama():
    try:
        from urllib.request import urlopen

        with urlopen("http://127.0.0.1:11434/api/tags", timeout=3) as response:
            response.read(1)
        line(True, "Ollama شغّال")
    except Exception:
        line(False, "Ollama مش شغّال", "لو محتاج توليد أفكار: نزّل Ollama من ollama.com وشغّله")


def check_fonts():
    folder = ROOT / "assets" / "fonts"
    fonts = []
    if folder.is_dir():
        fonts = sorted(p for p in folder.iterdir() if p.suffix.lower() in (".ttf", ".otf"))
    if fonts:
        line(True, "خط عربي في assets/fonts", fonts[0].name)
    else:
        line(False, "مفيش خط في assets/fonts", "اختياري: السكربتات هتستخدم خط النظام لو مفيش")


def main():
    fix_console()
    print("=" * 56)
    print(" فحص الإعدادات")
    print("=" * 56)

    version = sys.version_info
    py_ok = (version.major, version.minor) >= (3, 9)
    line(
        py_ok,
        "Python {0}.{1}.{2}".format(version.major, version.minor, version.micro),
        "" if py_ok else "محتاج Python 3.9 أو أحدث",
    )

    print("\nبرامج أساسية:")
    check_program("ffmpeg", "نزّله بالأمر: winget install --id Gyan.FFmpeg -e")
    check_program("ffprobe", "بييجي مع FFmpeg")

    print("\nمكتبات بايثون (السكربتات الجاهزة):")
    check_module("PIL", "pillow")
    check_module("arabic_reshaper", "arabic-reshaper")
    check_module("bidi", "python-bidi")

    print("\nمكتبات اختيارية:")
    check_module("piper_tts", "piper-tts", needed=False)
    check_module("faster_whisper", "faster-whisper", needed=False)
    check_module("rembg", "rembg", needed=False)
    check_module("moviepy", "moviepy", needed=False)

    print("\nحاجات تانية:")
    check_ollama()
    check_fonts()

    print("\nخلص الفحص. أي سطر فيه [--] اختياري إلا لو هتستخدم السكربت اللي محتاجه.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
