# Audio: تعليق صوتي عربي وتفريغ وتحسين جودة

كل الأدوات هنا مجانية. فيه أدوات بتشتغل أوفلاين تمامًا (Piper و Whisper و DeepFilterNet) وأداة واحدة محتاجة إنترنت (edge-tts).

## الأدوات

| الأداة | الوظيفة | الترخيص | أمر التثبيت | المستودع |
|---|---|---|---|---|
| Piper | تحويل النص لكلام عربي أوفلاين، صوت واضح وسريع | GPL-3.0 | `pip install piper-tts` | https://github.com/OHF-Voice/piper1-gpl |
| edge-tts | أصوات عربية طبيعية جدًا من خدمة متصفح Edge، محتاج إنترنت | LGPL-3.0 | `pip install edge-tts` | https://github.com/rany2/edge-tts |
| faster-whisper | تفريغ صوت لنص بوقت كل جملة، أسرع 4 مرات من Whisper العادي | MIT | `pip install faster-whisper` | https://github.com/SYSTRAN/faster-whisper |
| whisper.cpp | تفريغ أوفلاين خفيف بيشتغل على المعالج بس (للمتقدّمين) | MIT | `git clone https://github.com/ggml-org/whisper.cpp` | https://github.com/ggml-org/whisper.cpp |
| DeepFilterNet | شيل ضوضاء الخلفية من التسجيل الصوتي | MIT أو Apache-2.0 | `pip install deepfilternet` | https://github.com/Rikorose/DeepFilterNet |
| Audacity | برنامج تعديل صوت بالواجهة، للقص والتنقية اليدوية | GPL-3.0 | `winget install --id Audacity.Audacity -e` | https://github.com/audacity/audacity |

## أمثلة استخدام

### Piper (الأفضل للتعليق الصوتي العربي أوفلاين)

نزّل صوت عربي مرة واحدة:

```
python -m piper_tts.download_voices ar_JO-kareem-medium
```

بعدها حوّل أي نص لصوت:

```
python -m piper_tts -m ar_JO-kareem-medium -f voice.wav -- "أهلاً بيك، النهارده هنتكلم عن ثلاثة أفكار."
```

الأصوات العربية المتاحة: `ar_JO-kareem-low` (أسرع وأخف) و `ar_JO-kareem-medium` (أوضح).

### edge-tts (أصوات طبيعية أكتر، محتاج إنترنت)

```
edge-tts --voice ar-EG-SalmaNeural --text "مرحبا كيف حالك؟" --write-media voice.mp3
```

أصوات عربية تانية: `ar-EG-ShakirNeural` (راجل)، `ar-SA-HamedNeural`، `ar-SA-ZariyahNeural`.
لعرض كل الأصوات:

```
edge-tts --list-voices
```

### faster-whisper (تفريغ صوت لنص)

```
python -c "from faster_whisper import WhisperModel; m=WhisperModel('small', device='cpu', compute_type='int8'); s,_=m.transcribe('voice.wav', language='ar'); print('\n'.join(x.text for x in s))"
```

أول مرة بينزّل الموديل. `small` توازن كويس بين السرعة والدقة في العربي، و`medium` أدق وأبطأ.

### whisper.cpp (للمتقدّمين)

```
cd whisper.cpp
cmake -B build
cmake --build build -j
./build/bin/whisper-cli -m models/ggml-base.bin -l ar voice.wav
```

محتاج تنزّل ملف الموديل من صفحة releases بتاعة المستودع.

### DeepFilterNet (تنقية الصوت)

```
ffmpeg -i noisy.wav -ar 48000 -ac 1 noisy48k.wav
deepFilter noisy48k.wav -o clean/
```

الأداة بتشتغل على ملفات WAV بتردد 48 كيلوهرتز، عشان كده بنحوّل الأول بـ FFmpeg.

### Audacity

برنامج بواجهة رسومية: افتح الملف، علّم على الجزء اللي عايزه، وامسح أو استخدم Noise Reduction من قائمة Effect. مناسب للتنقية اليدوية والقص الدقيق.

## نصيحة عملية

سجّل بصوتك أنت لو تقدر، الصوت البشري بيكسب ثقة أكتر. لو هتستخدم TTS، اخلط بينه وبين صوتك، واستخدم Piper لو عايز خصوصية كاملة وأوفلاين.
