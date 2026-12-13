# البنية التحتية لصناعة المحتوى

مستودع فيه كل الأدوات اللي تحتاجها لصناعة المحتوى، كلها **مجانية ومفتوحة المصدر**:
توليد أفكار، بحث، كتابة سكريبت، تعليق صوتي عربي، صور، وتركيب فيديو.

مش لازم تكون مبرمج. كل خطوة هنا مشروحة بالعربي، والأوامر جاهزة للنسخ واللزق.

---

## إيه اللي هتعمله بالمستودع ده؟

- **شورتس يوتيوب**: نص قصير يتحول لصوت عربي + صور + ترجمة + فيديو عمودي جاهز.
- **فيديوهات طويلة**: سكريبت مقسّم أقسام يتحول لفيديو أفقي بترجمة ناعمة (تقدر تشغلها وتطفيها).
- **بوستات صور لفيسبوك**: مجموعة صور إعلانية بنص عربي مرسوم على الصورة، دفعة واحدة.
- **تعليق صوتي عربي**: تحوّل أي نص مكتوب لصوت، من غير ما تدفع ولا ترفع نصك على خدمة مدفوعة.
- **إعادة استخدام مقال**: مقال واحد يطلع منه 3 سكريبتات شورتس و5 بوستات فيسبوك، بموديل محلي على جهازك.
- **بنك أصول**: مكان واحد للصور والأغلفة والأصوات والخطوط، مع فهرس بيتحدّث بأمر واحد.

---

## المبدأ: مفيش فلوس ومفيش حدود مخفية

كل أداة في المستودع ده مفتوحة المصدر بترخيص واضح (MIT أو Apache أو GPL)، ومفيش نسخة مدفوعة ولا حد استخدام مخفي.
التراخيص كلها متجمعة في [CREDITS.md](CREDITS.md).

فيه حاجة واحدة تعرفها من الأول: بعض الأدوات بتشتغل **من غير إنترنت** (زي Piper للصوت و Whisper للتفريغ و FFmpeg للمونتاج)، وبعضها **محتاج إنترنت** (زي edge-tts اللي بيستخدم خدمة القراءة الصوتية بتاعة متصفح Edge، وتوليد الصور بموديلات كبيرة أول مرة بتنزّل أوزان الموديل).

---

## شكل المجلدات

```
Content-Creation-Infrastructure/
├── README.md              ابدأ من هنا
├── LICENSE                ترخيص المستودع (MIT)
├── CREDITS.md             تراخيص كل الأدوات والموديلات
├── requirements.txt       مكتبات بايثون الخفيفة
├── requirements-full.txt  كل المكتبات (تقيلة)
├── check_setup.py         بيقولك ناقصك إيه على الجهاز
├── Scripts/               أفكار، بحث، كتابة سكريبت
├── Audio/                 صوت، تعليق، تفريغ، تحسين جودة
├── Visuals/               صور، إزالة خلفية، معالجة
├── Video_Automation/      مونتاج، ترجمة، تصدير
├── Workflows/             4 وصفات جاهزة تمشي عليها خطوة خطوة
│   ├── 01_short_30s/      شورت 30 ثانية من نص
│   ├── 02_long_video/     فيديو طويل من سكريبت
│   ├── 03_ad_images/      دفعة صور إعلانية
│   └── 04_repurpose/      مقال واحد يطلع 3 شورتس + 5 بوستات
└── assets/                بنك الأصول: صور، أغلفة، أصوات، خطوط + INDEX.md اللي هيرسم النص
```

| المجلد | فيه إيه بالتفصيل |
|---|---|
| [Scripts](Scripts/README.md) | Ollama لتوليد الأفكار، trafilatura لبحث المقالات، yt-dlp لتنزيل فيديو للمراجعة |
| [Audio](Audio/README.md) | Piper و edge-tts للتعليق الصوتي، faster-whisper و whisper.cpp للتفريغ، DeepFilterNet لتنقية الصوت، Audacity للتعديل اليدوي |
| [Visuals](Visuals/README.md) | ComfyUI و Stable Diffusion WebUI و diffusers لتوليد الصور، rembg لإزالة الخلفية، Pillow و ImageMagick للمعالجة |
| [Video_Automation](Video_Automation/README.md) | FFmpeg و MoviePy و auto-editor و LosslessCut و SubtitleEdit |
| [Workflows](Workflows/README.md) | سكربتات جاهزة بتمشي لوحدها: شورت، فيديو طويل، صور إعلانية، إعادة استخدام مقال |
| [assets](assets/INDEX.md) | بنك الأصول: صور إعلانية، أغلفة شورتس، عينات أصوات، خطوط عربية، وفهرس بيتحدّث بأمر واحد |

---

## البداية من الصفر على ويندوز

الخطوات بالترتيب. لو خطوة نجحت، كمّل اللي بعدها.

### 1. بايثون

نزّله من https://www.python.org/downloads/

في أول شاشة في التسطيب، علّم على **Add python.exe to PATH** قبل ما تدوس Install.

بعد التسطيب افتح نافذة جديدة (Start ثم اكتب `cmd`) واكتب:

```
python --version
```

لازم يطلع رقم زي `Python 3.12.4`. لو طلع 3.9 أو أحدث فأنت تمام.

### 2. FFmpeg (برنامج المونتاج الأساسي)

افتح PowerShell (Start ثم اكتب `powershell`) واكتب:

```
winget install --id Gyan.FFmpeg -e
```

بعد ما يخلص، **اقفل النافذة وافتحها من جديد**، واكتب:

```
ffmpeg -version
```

لازم يطلع أول سطر فيه `ffmpeg version`. لو قال "مش معروف"، أعد فتح النافذة تاني أو أعد تشغيل الجهاز.

### 3. مكتبات بايثون

```
pip install -r requirements.txt
```

دي الخفيفة (صور ونص عربي). لما تحتاج الصوت والتفريغ:

```
pip install -r requirements-full.txt
```

### 4. Ollama (اختياري، لتوليد الأفكار من غير إنترنت)

```
irm https://ollama.com/install.ps1 | iex
```

بعدها نزّل موديل:

```
ollama pull qwen2.5
```

### 5. حمّل المستودع على جهازك

بعد ما يترفع على حسابك في GitHub:

```
git clone https://github.com/YOUR-USERNAME/Content-Creation-Infrastructure.git
cd Content-Creation-Infrastructure
```

أو نزّل ملف ZIP من GitHub وافك الضغط، وبعدها `cd` على المجلد.

### 6. اتأكد إن كل حاجة تمام

```
python check_setup.py
```

هيطبع لك قدام كل أداة `[OK]` أو `[--]` مع الأمر اللي تسطّبه بيه.

---

## البداية على الموبايل (أندرويد)

أقوى طريقة مجانية إنك تستخدم **Termux**. نزّله من F-Droid مش من جوجل بلاي:
https://f-droid.org/packages/com.termux/

وبعدها جوه Termux:

```
pkg update && pkg install python ffmpeg git
termux-setup-storage
```

`termux-setup-storage` بيسمح لـ Termux يشوف ملفاتك.

حاجات تعرفها عن الموبايل:

- FFmpeg و edge-tts و Pillow بيشتغلوا كويس على الموبايل.
- موديلات Piper و Whisper و توليد الصور تقيلة على الموبايل، وممكن تاخد وقت طويل أو تنفد منها الذاكرة. الأحسن تشتغل عليها على كمبيوتر.
- التصوير والمونتاج التقيل (فيديوهات طويلة) سيبها للكمبيوتر.

iPhone: مفيش Termux، فالأسهل تشتغل من كمبيوتر. لو مضطر، سيب النص والصور على أي استضافة ملفات ونزّلها على الكمبيوتر وقت التركيب.

---

## أول تجربة كاملة: شورت 30 ثانية

الوصفة دي بتاخد نص مكتوب وتطلع فيديو عمودي جاهز.

```
cd Workflows/01_short_30s
python 1_tts.py example_script.txt
python 2_subtitles.py build/voice.wav
python 3_make_short.py
```

النتيجة في `Workflows/01_short_30s/build/short.mp4`.

- الخطوة 1 بتحوّل كل سطر في الملف لصوت (Piper بالعربي، أو edge-tts لو اخترت).
- الخطوة 2 بتفرّغ الصوت وتكتب الترجمة.
- الخطوة 3 بتركّب الصور والصوت والترجمة في فيديو 1080x1920.

لو مش مسطّب faster-whisper، سيب الخطوة 2 وشغّل:

```
python 3_make_short.py --no-subs
```

الشرح الكامل في [Workflows/01_short_30s/README.md](Workflows/01_short_30s/README.md).

---

## أوامر جاهزة للنسخ

| عايز تعمل إيه | الأمر |
|---|---|
| أفكار فيديوهات | `python Scripts/idea_generator.py --topic "تعلم البرمجة" --count 5` |
| نص مقال من صفحة ويب | `trafilatura -u "https://example.com/article" > article.txt` |
| صوت عربي من نص | `python Workflows/01_short_30s/1_tts.py mytext.txt` |
| ترجمة من صوت | `python Workflows/01_short_30s/2_subtitles.py build/voice.wav` |
| شورت كامل | `python Workflows/01_short_30s/3_make_short.py` |
| فيديو طويل | `python Workflows/02_long_video/make_long_video.py example_sections.txt` |
| صور إعلانية بالجملة | `python Workflows/03_ad_images/make_ad_images.py` |
| مقال يطلع شورتس وبوستات | `python Workflows/04_repurpose/repurpose.py --url "رابط المقال"` |
| تسجيل ملف في بنك الأصول | `python assets/add_asset.py images/photo.png --note "صورة إعلان"` |
| إزالة خلفية صورة | `rembg i photo.jpg out.png` |
| قص أول 30 ثانية من فيديو | `ffmpeg -i in.mp4 -t 30 -c copy out.mp4` |
| شيل السكتات من فيديو | `auto-editor input.mp4 --edit audio:-19dB` |
| فحص الجهاز | `python check_setup.py` |

---

## مشاكل شائعة وحلولها

**`pip` مش معروف**
استخدم `python -m pip install ...` بدل `pip install ...`.

**`ffmpeg` مش معروف بعد التسطيب**
اقفل النافذة وافتحها من جديد، أو أعد تشغيل الجهاز.

**صوت Piper أول مرة بياخد وقت**
بينزّل موديل الصوت (~60 ميجا) مرة واحدة بس، وبعد كده بيشتغل من غير إنترنت.

**النص العربي طالع مقلوب أو الحروف مقطّعة في الصور**
استخدم سكربت `Workflows/03_ad_images/make_ad_images.py`، هو بيعالج الحروف العربية قبل الرسم.

**الترجمة طالعة غلط**
موديل `tiny` سريع بس ضعيف في العربي. استخدم `--model small` أو `--model medium`:

```
python 2_subtitles.py build/voice.wav --model small
```

**مفيش نت**
Piper و Whisper و FFmpeg بيشتغلوا أوفلاين بعد أول تنزيل. edge-tts محتاج نت.

**الجهاز بطيء أو الذاكرة بتخلص**
قلّل حجم الموديل (Piper: `ar_JO-kareem-low` بدل `medium`، Whisper: `tiny` بدل `small`)، واقفل البرامج التانية.

**عايز أرفع المستودع على GitHub**
من صفحة المستودع الفاضية على GitHub اتبع الخطوات اللي بيقولها (أو `git init` ثم `git add .` ثم `git commit -m "first"` ثم `git push`).

---

## الترخيص والحقوق

- كود المستودع ده تحت ترخيص MIT، شوف [LICENSE](LICENSE).
- كل أداة ليها ترخيصها، متجمّع في [CREDITS.md](CREDITS.md).
- النصوص والصور والفيديوهات اللي بتطلعها مسؤوليتك أنت. بعض الموديلات بترخيص بيسمح بالاستخدام التجاري وبعضها لأ، فاقرأ سطر الترخيص قبل ما تنشر أو تبيع.
- لما تنزّل فيديو من يوتيوب للمراجعة، متعملش إعادة نشر للمحتوى بتاع غيرك.
