# Video_Automation: مونتاج وترجمة وتصدير

## الأدوات

| الأداة | الوظيفة | الترخيص | أمر التثبيت | المستودع |
|---|---|---|---|---|
| FFmpeg | المحرك الأساسي لكل حاجة: قص، دمج، ترجمة محروقة، تصدير | LGPL-2.1+ (أجزاء GPL) | `winget install --id Gyan.FFmpeg -e` | https://github.com/FFmpeg/FFmpeg |
| MoviePy | مونتاج من بايثون بسطور قليلة | MIT | `pip install moviepy` | https://github.com/Zulko/moviepy |
| auto-editor | بيشيل السكتات والوقت الميت من الفيديو أوتوماتيك | Unlicense | `pip install auto-editor` | https://github.com/WyattBlue/auto-editor |
| LosslessCut | قص الفيديو من غير إعادة ترميز (سريع جدًا، بواجهة) | GPL-2.0 | من https://losslesscut.app | https://github.com/mifi/lossless-cut |
| SubtitleEdit | تعديل ملفات الترجمة بالواجهة (ويندوز) | MIT | من https://www.nikse.dk/subtitleedit | https://github.com/SubtitleEdit/subtitleedit |

## أمثلة استخدام

### FFmpeg

قص أول 30 ثانية من غير إعادة ترميز (سريع):

```
ffmpeg -i in.mp4 -t 30 -c copy out.mp4
```

سحب الصوت من فيديو:

```
ffmpeg -i in.mp4 -vn -ac 1 -ar 44100 voice.wav
```

حرق ترجمة على الفيديو:

```
ffmpeg -i in.mp4 -vf "subtitles=subs.srt:force_style='FontName=Tahoma,FontSize=22,Alignment=2'" -c:a copy out.mp4
```

تحويل فيديو أفقي لعامودي 1080x1920 بخلفية سودة:

```
ffmpeg -i in.mp4 -vf "scale=1080:-2,pad=1080:1920:0:(oh-ih)/2:color=black" -c:a copy out.mp4
```

### MoviePy

```python
from moviepy import VideoFileClip

clip = VideoFileClip("in.mp4").subclipped(10, 20).with_volume_scaled(0.8)
clip.write_videofile("out.mp4")
```

### auto-editor

```
auto-editor input.mp4 --edit audio:-19dB
```

بيقص الأجزاء الهادية اللي صوتها أقل من 19 ديسيبل. وبيضيف هامش بسيط حوالين كل قطعة:

```
auto-editor input.mp4 --edit audio:-19dB --margin 0.2sec
```

### LosslessCut

برنامج بواجهة: بتحمّل الفيديو، بتحدد البداية والنهاية، وتضغط تصدير. القص بيحصل من غير إعادة ترميز، فبيبقى سريع جدًا وجودة الفيديو زي ما هي.

### SubtitleEdit

برنامج ويندوز لتعديل ملفات SRT: تصحيح التوقيت، ترجمة، إصلاح النص العربي، وتحويل الصيغ.

## ليه FFmpeg هو الأساس؟

كل السكربتات في مجلد `Workflows` بتستخدم FFmpeg جوه. لو FFmpeg مش مسطّب، مفيش فيديو هيطلع.
