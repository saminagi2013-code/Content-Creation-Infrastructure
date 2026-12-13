# Scripts: أفكار، بحث، سكريبتات

المجلد ده فيه الأدوات اللي بتساعدك تجيب فكرة وتكتب سكريبت، وفيه سكربت جاهز بيولّد لك أفكار فيديوهات.

## الأدوات

| الأداة | الوظيفة | الترخيص | أمر التثبيت | المستودع |
|---|---|---|---|---|
| Ollama | بيشغّل موديل لغوي كبير على جهازك من غير إنترنت، لتوليد أفكار وسكريبتات بالعربي | MIT | ويندوز: `irm https://ollama.com/install.ps1 \| iex` | https://github.com/ollama/ollama |
| trafilatura | بيستخرج نص المقال من أي صفحة ويب نضيف، من غير إعلانات ولا قوائم | Apache-2.0 | `pip install trafilatura` | https://github.com/adbar/trafilatura |
| yt-dlp | بينزّل فيديو أو الترجمة من يوتيوب للمراجعة والبحث | Unlicense | `pip install -U yt-dlp` | https://github.com/yt-dlp/yt-dlp |

## أمثلة استخدام

### Ollama

```
ollama pull qwen2.5
ollama run qwen2.5 "اكتب 5 أفكار شورتس عن تعلم البرمجة للمبتدئين، كل فكرة في سطر"
```

بعد كده تقدر تكلمه من غير إنترنت خالص. الموديل بيقعد في الذاكرة، ولو قفلت الجهاز بيرجع يشتغل عادي.

### trafilatura

```
trafilatura -u "https://example.com/article" > article.txt
```

الأمر بيطبع النص النضيف بس، وتحويله لملف بـ `>`.

### yt-dlp

```
yt-dlp --skip-download --write-auto-subs --sub-langs "ar.*" "https://www.youtube.com/watch?v=XXXXXXXXXXX"
```

بينزّل الترجمة التلقائية بس من غير الفيديو. غيّر `XXXXXXXXXXX` بمعرّف الفيديو (الجزء اللي بعد `v=` في الرابط).

**تنبيه**: استخدمه للمراجعة والبحث الشخصي. متعيدش نشر محتوى غيرك.

## سكربت جاهز: توليد أفكار

`idea_generator.py` بيكلم Ollama وبيطلع لك أفكار بشكل منظم.

```
python idea_generator.py --topic "تعلم البرمجة" --count 5
```

خيارات:

- `--topic` الموضوع (مطلوب)
- `--count` عدد الأفكار، الافتراضي 5
- `--style` نوع المحتوى: `shorts` أو `long` أو `post`، الافتراضي `shorts`
- `--model` اسم الموديل في Ollama، الافتراضي `qwen2.5`
- `--url` عنوان خدمة Ollama، الافتراضي `http://127.0.0.1:11434`
- `--out` يحفظ النتيجة في ملف نصي

مثال:

```
python idea_generator.py --topic "التسويق للمشاريع الصغيرة" --count 10 --style long --out ideas.txt
```

لو طلع لك خطأ "مش لاقي Ollama"، شغّل Ollama الأول (افتح برنامج Ollama من قائمة ابدأ) وجرب تاني.
