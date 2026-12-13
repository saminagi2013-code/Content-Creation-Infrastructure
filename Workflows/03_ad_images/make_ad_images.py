#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""دفعة صور إعلانية بنص عربي مرسوم على الصورة.

مثال:
    python make_ad_images.py

بيقرا ملف CSV فيه الأعمدة دي: file, headline, sub, cta
وبيطلع صورة لكل سطر في مجلد output.

محتاج: Pillow + arabic-reshaper + python-bidi
"""

import argparse
import csv
import os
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
IMAGE_SUFFIXES = (".jpg", ".jpeg", ".png", ".webp", ".bmp")


def fix_console():
    if sys.platform == "win32":
        for stream in (sys.stdout, sys.stderr):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def hex_color(value):
    value = value.strip().lstrip("#")
    if len(value) == 3:
        value = "".join(char * 2 for char in value)
    if len(value) != 6:
        raise ValueError("لون غير مفهوم: " + value)
    return tuple(int(value[index : index + 2], 16) for index in (0, 2, 4))


def shade(color, factor):
    return tuple(max(0, min(255, int(round(channel * factor)))) for channel in color)


def find_font(size, custom=None):
    candidates = []
    if custom:
        candidates.append(Path(custom))
    folder = Path(__file__).resolve().parents[2] / "assets" / "fonts"
    if folder.is_dir():
        candidates += sorted(
            path for path in folder.iterdir() if path.suffix.lower() in (".ttf", ".otf")
        )
    if os.name == "nt":
        candidates += [
            Path("C:/Windows/Fonts/tahoma.ttf"),
            Path("C:/Windows/Fonts/arial.ttf"),
            Path("C:/Windows/Fonts/segoeui.ttf"),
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


def shape(text):
    """معالجة يدوية للحروف لما الخط مايكونش بيدعم التنسيق التلقائي."""
    if arabic_reshaper is None or get_display is None:
        return text
    try:
        return get_display(arabic_reshaper.reshape(text))
    except Exception:
        return text


def text_width(draw, text, font):
    if HAS_RAQM:
        return draw.textlength(text, font=font, direction="rtl", language="ar")
    return draw.textlength(shape(text), font=font)


def arabic_text(draw, xy, text, font, fill, anchor=None):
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


def wrap(draw, text, font, max_width):
    if not text:
        return []
    lines = []
    current = ""
    for word in text.split():
        trial = (current + " " + word).strip()
        if text_width(draw, trial, font) <= max_width or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def cover_crop(source, width, height):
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
    return image.crop((left, top, left + width, top + height))


def gradient(width, height, top_color, bottom_color):
    image = Image.new("RGB", (width, height))
    draw = ImageDraw.Draw(image)
    steps = max(1, height - 1)
    for y in range(height):
        ratio = y / float(steps)
        color = tuple(
            int(round(a + (b - a) * ratio)) for a, b in zip(top_color, bottom_color)
        )
        draw.line([(0, y), (width, y)], fill=color)
    return image


def plan_layout(draw, size, margin, headline, sub, cta, custom_font):
    """بيحدد مقاسات الخطوط وعدد السطور بحيث النص يدخل في الصورة."""
    max_width = size - 2 * margin - 40
    scale = 1.0
    plan = None
    for _ in range(7):
        head_font = find_font(max(18, int(size / 12.0 * scale)), custom_font)
        sub_font = find_font(max(12, int(size / 24.0 * scale)), custom_font)
        cta_font = find_font(max(10, int(size / 30.0 * scale)), custom_font)
        head_lines = wrap(draw, headline, head_font, max_width)
        sub_lines = wrap(draw, sub, sub_font, max_width)
        head_height = int(head_font.size * 1.35)
        sub_height = int(sub_font.size * 1.45)
        pill_height = int(cta_font.size * 2.2) if cta else 0
        block = len(head_lines) * head_height
        if sub_lines:
            block += 22 + len(sub_lines) * sub_height
        if cta:
            block += 30 + pill_height
        plan = {
            "head_font": head_font,
            "sub_font": sub_font,
            "cta_font": cta_font,
            "head_lines": head_lines,
            "sub_lines": sub_lines,
            "head_height": head_height,
            "sub_height": sub_height,
            "pill_height": pill_height,
            "block": block,
        }
        if block <= size - margin - int(size * 0.30):
            break
        scale *= 0.9
    return plan


def make_image(row, out_path, args, backgrounds, index):
    size = args.size
    margin = max(24, size // 18)

    if backgrounds:
        image = cover_crop(backgrounds[index % len(backgrounds)], size, size)
    else:
        base = hex_color(args.bg_color)
        image = gradient(size, size, base, shade(base, 0.35))

    headline = row.get("headline", "").strip()
    sub = row.get("sub", "").strip()
    cta = row.get("cta", "").strip()
    accent = hex_color(args.accent)

    measuring = ImageDraw.Draw(image)
    plan = plan_layout(measuring, size, margin, headline, sub, cta, args.font)
    top = size - margin - plan["block"]

    overlay = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    overlay_draw = ImageDraw.Draw(overlay)
    overlay_draw.rounded_rectangle(
        (margin // 2, max(0, top - 40), size - margin // 2, size - margin // 2),
        radius=48,
        fill=(0, 0, 0, 180),
    )
    image = Image.alpha_composite(image.convert("RGBA"), overlay).convert("RGB")
    draw = ImageDraw.Draw(image)

    right = size - margin - 20
    y = top
    for line in plan["head_lines"]:
        arabic_text(draw, (right, y), line, plan["head_font"], (255, 255, 255), anchor="ra")
        y += plan["head_height"]

    if plan["sub_lines"]:
        y += 22
        for line in plan["sub_lines"]:
            arabic_text(draw, (right, y), line, plan["sub_font"], (226, 226, 226), anchor="ra")
            y += plan["sub_height"]

    if cta:
        y += 30
        pill_width = int(text_width(draw, cta, plan["cta_font"])) + int(
            plan["cta_font"].size * 1.6
        )
        pill = (right - pill_width, y, right, y + plan["pill_height"])
        draw.rounded_rectangle(pill, radius=plan["pill_height"] // 2, fill=accent)
        arabic_text(
            draw,
            ((pill[0] + pill[2]) // 2, (pill[1] + pill[3]) // 2),
            cta,
            plan["cta_font"],
            (17, 17, 17),
            anchor="mm",
        )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    image.save(out_path, "PNG")
    return out_path


def read_rows(csv_path):
    path = Path(csv_path)
    if not path.is_file():
        sys.exit("مش لاقي ملف الـ CSV: " + str(csv_path))
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        rows = []
        for row in reader:
            cleaned = {
                (key or "").strip().lower(): (value or "").strip()
                for key, value in row.items()
            }
            if cleaned.get("headline") or cleaned.get("file"):
                rows.append(cleaned)
    if not rows:
        sys.exit("الـ CSV فاضي. لازم يكون فيه عمود headline على الأقل.")
    return rows


def main():
    fix_console()
    parser = argparse.ArgumentParser(description="دفعة صور إعلانية بنص عربي.")
    parser.add_argument(
        "--csv", default=str(SCRIPT_DIR / "example_captions.csv"), help="ملف البيانات"
    )
    parser.add_argument(
        "--out", default=str(SCRIPT_DIR / "output"), help="مجلد الصور الناتجة"
    )
    parser.add_argument("--size", type=int, default=1080, help="مقاس الصورة بالمربع")
    parser.add_argument(
        "--bg-dir", default=str(SCRIPT_DIR / "backgrounds"), help="مجلد خلفيات اختياري"
    )
    parser.add_argument("--bg-color", default="#12203A", help="لون الخلفية لو مفيش صور")
    parser.add_argument("--accent", default="#F5C518", help="لون زر الدعوة")
    parser.add_argument("--font", default=None, help="مسار ملف خط عربي")
    args = parser.parse_args()

    if arabic_reshaper is None and not HAS_RAQM:
        sys.exit(
            "محتاج دعم العربي. سطّب:\n    pip install arabic-reshaper python-bidi"
        )

    rows = read_rows(args.csv)
    backgrounds = []
    if Path(args.bg_dir).is_dir():
        backgrounds = sorted(
            path
            for path in Path(args.bg_dir).iterdir()
            if path.suffix.lower() in IMAGE_SUFFIXES
        )

    print("عدد الصور المطلوبة: {0}".format(len(rows)))
    if backgrounds:
        print("خلفيات من: {0}".format(args.bg_dir))
    else:
        print("مفيش خلفيات، هستخدم تدرج لوني.")

    out_dir = Path(args.out)
    for index, row in enumerate(rows):
        name = row.get("file") or "ad_{0:02d}".format(index + 1)
        name = Path(name).stem
        out_path = out_dir / (name + ".png")
        make_image(row, out_path, args, backgrounds, index)
        print("  {0}".format(out_path))

    print("\nخلصت. الصور في: {0}".format(out_dir.resolve()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
