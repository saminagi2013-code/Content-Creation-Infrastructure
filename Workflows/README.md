# Workflows: وصفات جاهزة

كل مجلد هنا وصفة كاملة: سكربتات بتمشي ورا بعض، وملف شرح، ومثال جاهز تجربه فورًا.

| الوصفة | بتعمل إيه | بتطلع إيه |
|---|---|---|
| [01_short_30s](01_short_30s/README.md) | نص قصير يتحول لصوت + ترجمة + فيديو عمودي | `build/short.mp4` بمقاس 1080x1920 |
| [02_long_video](02_long_video/README.md) | سكريبت مقسّم أقسام يتحول لفيديو أفقي بترجمة ناعمة | `build/long.mp4` بمقاس 1920x1080 |
| [03_ad_images](03_ad_images/README.md) | دفعة صور إعلانية بنص عربي من ملف CSV | صور PNG بمقاس 1080x1080 |
| [04_repurpose](04_repurpose/README.md) | مقال واحد يتحول لـ3 سكريبتات شورتس + 5 بوستات فيسبوك بموديل محلي | مجلد منظم فيه ملفات Markdown + خطة محتوى |

## قبل ما تبدأ

1. FFmpeg مسطّب (`ffmpeg -version` بيرد عليك).
2. المكتبات: `pip install -r requirements.txt`
3. للصوت: `pip install piper-tts` أو `pip install edge-tts`
4. للتفريغ: `pip install faster-whisper`

اتأكد من كل ده بأمر واحد:

```
python check_setup.py
```

## القاعدة العامة

كل السكربتات بتقرا من ملفات نصية بسيطة، وبتكتب نواتجها في مجلد `build` أو `output` جوه مجلد الوصفة.
المجلدات دي متجاهلة في `.gitignore`، يعني مش هتترفع على GitHub بالغلط.
