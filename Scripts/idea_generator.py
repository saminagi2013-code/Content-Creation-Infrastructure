#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""توليد أفكار فيديوهات من موديل محلي على جهازك (Ollama).

مثال:
    python idea_generator.py --topic "تعلم البرمجة" --count 5

محتاج Ollama شغّال، وموديل مسحوب:
    ollama pull qwen2.5
"""

import argparse
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

STYLES = {
    "shorts": "فيديوهات قصيرة (شورتس) أقل من 60 ثانية",
    "long": "فيديوهات طويلة من 8 لـ 15 دقيقة",
    "post": "بوستات صور لفيسبوك",
}

PROMPT = """أنت كاتب محتوى عربي محترف.

اكتب {count} أفكار {style} عن الموضوع ده: {topic}

لكل فكرة اكتب ثلاث حاجات:
1. العنوان
2. أول جملة (الخطاف) اللي تمسك المشاهد
3. النقطة الأساسية في سطر واحد

اكتب بعربي مبسط، من غير مقدمات ولا كلام زيادة. رقم الأفكار من 1."""


def fix_console():
    if sys.platform == "win32":
        for stream in (sys.stdout, sys.stderr):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def ask_ollama(url, model, prompt, timeout):
    """بيبعت الطلب لخدمة Ollama المحلية ويرجع النص."""
    payload = json.dumps(
        {"model": model, "prompt": prompt, "stream": False}, ensure_ascii=False
    ).encode("utf-8")
    request = urllib.request.Request(
        url.rstrip("/") + "/api/generate",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        body = json.loads(response.read().decode("utf-8"))
    return (body.get("response") or "").strip()


def main():
    fix_console()
    parser = argparse.ArgumentParser(
        description="توليد أفكار محتوى من موديل محلي على جهازك."
    )
    parser.add_argument("--topic", required=True, help="الموضوع")
    parser.add_argument("--count", type=int, default=5, help="عدد الأفكار (افتراضي 5)")
    parser.add_argument(
        "--style",
        choices=sorted(STYLES.keys()),
        default="shorts",
        help="نوع المحتوى (افتراضي shorts)",
    )
    parser.add_argument("--model", default="qwen2.5", help="اسم الموديل في Ollama")
    parser.add_argument(
        "--url", default="http://127.0.0.1:11434", help="عنوان خدمة Ollama"
    )
    parser.add_argument("--out", default=None, help="يحفظ النتيجة في ملف نصي")
    parser.add_argument(
        "--timeout", type=int, default=600, help="أقصى وقت انتظار بالثواني"
    )
    args = parser.parse_args()

    prompt = PROMPT.format(
        count=args.count, style=STYLES[args.style], topic=args.topic
    )

    print("بكلّم Ollama على {0} بموديل {1} ...".format(args.url, args.model))
    try:
        text = ask_ollama(args.url, args.model, prompt, args.timeout)
    except urllib.error.URLError as error:
        reason = getattr(error, "reason", error)
        sys.exit(
            "مش قادر أوصل لـ Ollama ({0}).\n"
            "اتأكد إن برنامج Ollama مفتوح، وإنك نزّلت الموديل:\n"
            "    ollama pull {1}".format(reason, args.model)
        )
    except Exception as error:
        sys.exit("حصل خطأ أثناء الكلام مع Ollama: {0}".format(error))

    if not text:
        sys.exit("Ollama رجع رد فاضي. جرّب موديل تاني أو أعد المحاولة.")

    print("\n" + text + "\n")

    if args.out:
        Path(args.out).write_text(text + "\n", encoding="utf-8")
        print("اتحفظت في: {0}".format(args.out))

    return 0


if __name__ == "__main__":
    sys.exit(main())
