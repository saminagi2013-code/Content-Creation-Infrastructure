#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""إعادة استخدام مقال: يطلّع منه سكريبتات شورتس وبوستات فيسبوك.

مثال:
    python repurpose.py --url "https://aiinarabic2026.blogspot.com/2026/12/pdf.html"

أو من ملف نصي:
    python repurpose.py --file article.txt

المخرجات في مجلد build/repurpose/<اسم المقال>/:
    shorts/short_01.md ...   سكريبتات الشورتس
    posts/post_01.md ...     بوستات فيسبوك
    content_plan.md          كل المحتوى في ملف واحد
    article.txt              النص اللي اتقرا من المقال
    meta.json                بيانات التشغيل

محتاج: Ollama شغّال + موديل مسحوب، وtrafilatura لو بتقرا من رابط.
"""

import argparse
import json
import re
import sys
import unicodedata
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent

SHORT_PROMPT = """المقال:
\"\"\"
{article}
\"\"\"

اكتب سكريبت شورت واحد بس (رقم {index} من {total}) عن فكرة من المقال.
{avoid}
اتبع القالب ده بالحرف، ومتكتبش أي كلام بره القالب:

العنوان: عنوان قصير
1. جملة
2. جملة
3. جملة
4. جملة
5. جملة
6. جملة

قواعد:
- فكرة واحدة بس، ومهمة واحدة على الشاشة.
- أول جملة توصل النتيجة أو الوعد في أول 3 ثواني.
- من 6 لـ 8 جمل قصيرة، كل جملة تنفع تتقرا بصوت عالي.
- ممنوع الدين والسياسة والرياضة.
- ممنوع أي شرح أو تعليق أو أرقام ثواني أو كلام عن نفسك.
- بالعربي المبسط."""

POST_PROMPT = """المقال:
\"\"\"
{article}
\"\"\"

اكتب بوست فيسبوك واحد بس (رقم {index} من {total}) من المقال.
{avoid}
اتبع القالب ده بالحرف، ومتكتبش أي كلام بره القالب:

هوك: جملة أولى تشد القارئ
جملة
جملة
جملة
دعوة: جملة أخيرة فيها طلب واضح

قواعد:
- أول سطر هوك قوي، مش سؤال عادي.
- من 3 لـ 5 سطور قصيرة.
- آخر سطر دعوة واضحة (اكتب كلمة تم في كومنت، أو شير لو فادك).
- ممنوع الدين والسياسة والرياضة.
- ممنوع أي شرح أو تعليق أو كلام عن نفسك.
- بالعربي المبسط، وهاشتاج واحد بالكتير."""


def fix_console():
    if sys.platform == "win32":
        for stream in (sys.stdout, sys.stderr):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def slugify(text, fallback="article"):
    """بيحوّل عنوان المقال لاسم مجلد مقبول."""
    text = unicodedata.normalize("NFKC", text or "").strip()
    text = re.sub(r"[^\w\u0600-\u06FF\- ]+", " ", text)
    text = re.sub(r"\s+", "-", text).strip("-")
    return text[:50] or fallback


def fetch_article(url):
    try:
        import trafilatura
    except ImportError:
        sys.exit(
            "محتاج trafilatura عشان تقرا من رابط:\n    pip install trafilatura\n"
            "أو نزّل المقال وحطه في ملف واستخدم: --file article.txt"
        )
    print("بنقرا المقال من الرابط ...")
    downloaded = trafilatura.fetch_url(url)
    if not downloaded:
        sys.exit("مش قادر أفتح الرابط: " + url)
    text = trafilatura.extract(downloaded, include_comments=False, include_tables=False)
    title = ""
    match = re.search(r"<title[^>]*>(.*?)</title>", downloaded, re.S | re.I)
    if match:
        title = re.sub(r"\s+", " ", match.group(1)).strip()
    if not text or len(text) < 200:
        sys.exit(
            "المقال قصير أو الصفحة مش فيها نص واضح. جرّب رابط المقال نفسه، "
            "أو انسخ النص في ملف واستخدم: --file article.txt"
        )
    return text, title


def read_file(path):
    target = Path(path)
    if not target.is_file():
        sys.exit("مش لاقي الملف: " + str(path))
    text = target.read_text(encoding="utf-8-sig").strip()
    if len(text) < 200:
        sys.exit("النص قصير جدًا (أقل من 200 حرف).")
    return text, target.stem


def ask_ollama(base_url, model, prompt, timeout, temperature, num_predict):
    payload = json.dumps(
        {
            "model": model,
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": temperature, "num_predict": num_predict},
        },
        ensure_ascii=False,
    ).encode("utf-8")
    request = urllib.request.Request(
        base_url.rstrip("/") + "/api/generate",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        body = json.loads(response.read().decode("utf-8"))
    return (body.get("response") or "").strip()


def clean_block(block):
    """بيشيل زخرفة الماركداون والسطور الفاضية الزيادة."""
    lines = []
    for line in block.replace("**", "").replace("##", "").splitlines():
        line = line.strip()
        if not line:
            continue
        lines.append(line)
    return "\n".join(lines)


def title_of(block):
    """أول عنوان في البلوك، عشان نمنع التكرار في اللي بعده."""
    for line in block.splitlines():
        cleaned = line.strip()
        if cleaned.startswith("العنوان"):
            return cleaned.split(":", 1)[-1].strip()
        if cleaned.startswith("هوك"):
            return cleaned.split(":", 1)[-1].strip()
    return block.splitlines()[0].strip() if block else ""


def check_piece(block, kind):
    """بيطلع تحذيرات بسيطة لو القطعة شكلها مش مظبوط."""
    warnings = []
    lines = [line for line in block.splitlines() if line.strip()]
    body_lines = [line for line in lines if not line.startswith(("العنوان", "هوك", "دعو"))]
    if kind == "short" and len(body_lines) < 6:
        warnings.append("عدد السطور {0} (المطلوب 6 على الأقل)".format(len(body_lines)))
    if kind == "post" and len(body_lines) > 6:
        warnings.append("البوست طويل ({0} سطور)".format(len(body_lines)))
    if re.search(r"[A-Za-z]*[a-z][A-Za-z]*", block):
        warnings.append("فيه كلمات إنجليزي جوه النص")
    if re.search(r"[\u4e00-\u9fff]", block):
        warnings.append("فيه حروف صيني جوه النص")
    return warnings


def avoid_text(used):
    if not used:
        return ""
    return "متكررش الأفكار أو العناوين دي: " + " | ".join(used[-8:]) + "\n"


def generate_series(kind, args, article):
    """بيولّد كل قطعة في طلب لوحدها، عشان الموديلات الصغيرة تلتزم بالقالب."""
    total = args.shorts if kind == "short" else args.posts
    template = SHORT_PROMPT if kind == "short" else POST_PROMPT
    label = "شورت" if kind == "short" else "بوست"
    limit = 450 if kind == "short" else 320
    blocks = []
    used = []
    for index in range(1, total + 1):
        print("  بنكتب {0} {1} من {2} ...".format(label, index, total))
        prompt = template.format(
            article=article,
            index=index,
            total=total,
            avoid=avoid_text(used),
        )
        try:
            raw = ask_ollama(
                args.url_ollama,
                args.model,
                prompt,
                args.timeout,
                args.temperature,
                limit,
            )
        except urllib.error.URLError as error:
            sys.exit(
                "مش قادر أوصل لـ Ollama ({0}).\nاتأكد إنه مفتوح وإن الموديل موجود:\n"
                "    ollama pull {1}".format(getattr(error, "reason", error), args.model)
            )
        except Exception as error:
            sys.exit(
                "Ollama رجّع خطأ: {0}\n"
                "لو الرسالة Internal Server Error، غالبًا الذاكرة مش كفاية للموديل. "
                "جرّب موديل أصغر.".format(error)
            )
        block = clean_block(raw)
        if not block:
            print("    (رد فاضي، هنجرب تاني)")
            continue
        blocks.append(block)
        used.append(title_of(block))
        for warning in check_piece(block, kind):
            print("    تنبيه: " + warning)
    return blocks


def write_pieces(folder, blocks, prefix, count, source, model, label):
    folder.mkdir(parents=True, exist_ok=True)
    for index in range(count):
        path = folder / ("{0}_{1:02d}.md".format(prefix, index + 1))
        if index < len(blocks):
            body = blocks[index]
        else:
            body = "(الموديل مطلعش ده. جرّب موديل أكبر أو شغّل الأمر تاني.)"
        header = "# {0} {1}\n\nالمصدر: {2}\nالموديل: {3}\n\n".format(
            label, index + 1, source, model
        )
        path.write_text(header + body + "\n", encoding="utf-8")


def main():
    fix_console()
    parser = argparse.ArgumentParser(
        description="إعادة استخدام مقال: سكريبتات شورتس + بوستات فيسبوك."
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--url", help="رابط المقال")
    group.add_argument("--file", help="ملف نصي فيه المقال")
    parser.add_argument("--model", default="qwen2.5", help="موديل Ollama (افتراضي qwen2.5)")
    parser.add_argument("--shorts", type=int, default=3, help="عدد الشورتس (افتراضي 3)")
    parser.add_argument("--posts", type=int, default=5, help="عدد البوستات (افتراضي 5)")
    parser.add_argument("--out", default=str(SCRIPT_DIR / "build" / "repurpose"))
    parser.add_argument("--url-ollama", default="http://127.0.0.1:11434")
    parser.add_argument("--temperature", type=float, default=0.8)
    parser.add_argument("--timeout", type=int, default=900)
    parser.add_argument(
        "--max-chars",
        type=int,
        default=6000,
        help="أقصى عدد حروف من المقال تتبعت للموديل (قلّلها لو الجهاز بطيء)",
    )
    parser.add_argument("--dry-run", action="store_true", help="يطبع الخطوات بس")
    args = parser.parse_args()

    if args.url:
        article, title = fetch_article(args.url)
        source = args.url
    else:
        article, title = read_file(args.file)
        source = str(Path(args.file).resolve())

    if len(article) > args.max_chars:
        article = article[: args.max_chars].rsplit(" ", 1)[0]

    print("عنوان المقال: {0}".format(title or "(بدون عنوان)"))
    print("عدد حروف المقال اللي هتتبعت: {0}".format(len(article)))

    slug = slugify(title, fallback="article")
    out_dir = Path(args.out).resolve() / slug
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "article.txt").write_text(article + "\n", encoding="utf-8")

    if args.dry_run:
        print("\n--- برومبت الشورت الأول ---\n" + SHORT_PROMPT.format(
            article=article, index=1, total=args.shorts, avoid=""
        ))
        print("\n--- برومبت البوست الأول ---\n" + POST_PROMPT.format(
            article=article, index=1, total=args.posts, avoid=""
        ))
        print("\n(تجربة بدون تنفيذ. شيل --dry-run عشان يشتغل فعلاً.)")
        return 0

    print("\nبنولّد سكريبتات الشورتس بموديل {0} ...".format(args.model))
    shorts = generate_series("short", args, article)

    print("بنولّد بوستات فيسبوك ...")
    posts = generate_series("post", args, article)

    shorts_dir = out_dir / "shorts"
    posts_dir = out_dir / "posts"
    write_pieces(shorts_dir, shorts, "short", args.shorts, source, args.model, "شورت")
    write_pieces(posts_dir, posts, "post", args.posts, source, args.model, "بوست")

    plan_lines = [
        "# خطة محتوى من مقال: {0}".format(title or slug),
        "",
        "المصدر: {0}".format(source),
        "الموديل: {0}".format(args.model),
        "التاريخ: {0}".format(datetime.now().strftime("%Y-%m-%d %H:%M")),
        "",
        "## سكريبتات الشورتس",
        "",
    ]
    for index, block in enumerate(shorts, start=1):
        plan_lines.append("### شورت {0}".format(index))
        plan_lines.append("")
        plan_lines.append(block)
        plan_lines.append("")
    plan_lines.append("## بوستات فيسبوك")
    plan_lines.append("")
    for index, block in enumerate(posts, start=1):
        plan_lines.append("### بوست {0}".format(index))
        plan_lines.append("")
        plan_lines.append(block)
        plan_lines.append("")
    (out_dir / "content_plan.md").write_text("\n".join(plan_lines), encoding="utf-8")

    meta = {
        "source": source,
        "title": title,
        "model": args.model,
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "article_chars": len(article),
        "shorts_written": len(shorts),
        "posts_written": len(posts),
        "shorts_requested": args.shorts,
        "posts_requested": args.posts,
    }
    (out_dir / "meta.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    print("\nخلصنا. النواتج في: {0}".format(out_dir))
    print("  سكريبتات شورتس: {0} من {1}".format(len(shorts), args.shorts))
    print("  بوستات: {0} من {1}".format(len(posts), args.posts))
    if len(shorts) < args.shorts or len(posts) < args.posts:
        print("تنبيه: في قطع ناقصة. جرّب تشغّل الأمر تاني أو تستخدم موديل أكبر.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
