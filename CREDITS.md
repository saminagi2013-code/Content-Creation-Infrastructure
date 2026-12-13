# الشكر والتراخيص

المستودع ده بيستخدم أدوات مفتوحة المصدر كتبها ناس تانية. كل أداة ليها ترخيصها، والتراخيص كلها مجانية وبسمح بالاستخدام الشخصي والتجاري إلا لو مكتوب غير كده في الجدول.

آخر مراجعة للتراخيص: ديسمبر 2026. لو لقيت ترخيص اتغيّر، افتح Issue.

## الأدوات

### Scripts

| الأداة | الترخيص | المستودع الرسمي |
|---|---|---|
| Ollama | MIT | https://github.com/ollama/ollama |
| trafilatura | Apache-2.0 | https://github.com/adbar/trafilatura |
| yt-dlp | Unlicense | https://github.com/yt-dlp/yt-dlp |

### Audio

| الأداة | الترخيص | المستودع الرسمي |
|---|---|---|
| Piper (piper1-gpl) | GPL-3.0 | https://github.com/OHF-Voice/piper1-gpl |
| edge-tts | LGPL-3.0 (ملف واحد MIT) | https://github.com/rany2/edge-tts |
| faster-whisper | MIT | https://github.com/SYSTRAN/faster-whisper |
| whisper.cpp | MIT | https://github.com/ggml-org/whisper.cpp |
| DeepFilterNet | MIT أو Apache-2.0 (تختار) | https://github.com/Rikorose/DeepFilterNet |
| Audacity | GPL-3.0 | https://github.com/audacity/audacity |

### Visuals

| الأداة | الترخيص | المستودع الرسمي |
|---|---|---|
| ComfyUI | GPL-3.0 | https://github.com/Comfy-Org/ComfyUI |
| Stable Diffusion WebUI (AUTOMATIC1111) | AGPL-3.0 | https://github.com/AUTOMATIC1111/stable-diffusion-webui |
| diffusers | Apache-2.0 | https://github.com/huggingface/diffusers |
| rembg | MIT | https://github.com/danielgatis/rembg |
| Pillow | MIT-CMU | https://github.com/python-pillow/Pillow |
| ImageMagick | ImageMagick License | https://github.com/ImageMagick/ImageMagick |

### Video_Automation

| الأداة | الترخيص | المستودع الرسمي |
|---|---|---|
| FFmpeg | LGPL-2.1+ (أجزاء اختيارية GPL-2.0+) | https://github.com/FFmpeg/FFmpeg |
| MoviePy | MIT | https://github.com/Zulko/moviepy |
| auto-editor | Unlicense | https://github.com/WyattBlue/auto-editor |
| LosslessCut | GPL-2.0 | https://github.com/mifi/lossless-cut |
| SubtitleEdit | MIT | https://github.com/SubtitleEdit/subtitleedit |

### مكتبات بايثون مساعدة

| المكتبة | الترخيص | المستودع |
|---|---|---|
| arabic-reshaper | MIT | https://github.com/mpcabd/python-arabic-reshaper |
| python-bidi | LGPL | https://github.com/MeirKriheli/python-bidi |

## الخطوط

| الخط | الترخيص | منين |
|---|---|---|
| Noto Naskh Arabic | SIL Open Font License 1.1 | https://github.com/notofonts/arabic |
| Noto Sans Arabic | SIL Open Font License 1.1 | https://github.com/notofonts/arabic |

خط **Noto Naskh Arabic** (Regular و Bold) محفوظ فعلاً في `assets/fonts/` مع ملف ترخيصه `OFL.txt`،
لأن رخصة SIL OFL 1.1 بتسمح بإعادة التوزيع مع نص الترخيص. أي خط تاني تجيبه، حطه في نفس المجلد.

## الموديلات (أوزان الموديل مش كود)

- **Piper voices**: كل صوت ليه ترخيصه الخاص، شوف https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/LICENSING.md وملف `MODEL_CARD` بتاع الصوت اللي بتنزّله.
- **Whisper models**: أوزان Whisper من OpenAI بترخيص MIT، لكن راجع صفحة الموديل على Hugging Face قبل الاستخدام التجاري.
- **موديلات الصور (Stable Diffusion وغيرها)**: التراخيص بتختلف (بعضها CreativeML OpenRAIL-M وبعضها لأغراض بحثية بس). راجع ترخيص الموديل نفسه قبل أي استخدام تجاري.
- **موديلات Ollama**: كل موديل ليه ترخيصه (مثلاً Qwen بترخيص Apache-2.0). شوف صفحة الموديل على ollama.com/library.

## ملاحظات مهمة

1. **edge-tts** بيستخدم خدمة القراءة الصوتية بتاعة متصفح مايكروسوفت Edge. الخدمة مجانية لكنها مش خدمة رسمية مخصصة للاستخدام البرمجي، فراجع شروط مايكروسوفت قبل الاستخدام التجاري الكبير. لو عايز حل مفتوح بالكامل وأوفلاين، استخدم Piper.
2. **GPL و AGPL**: لو عدّلت في كود أداة GPL (زي Piper أو ComfyUI) ووزّعتها، لازم تشارك التعديلات تحت نفس الترخيص. استخدام الأداة نفسها في شغلك مش بيخلي شغلك تحت GPL.
3. **FFmpeg**: البيلد الرسمي على ويندوز (Gyan.FFmpeg) بييجي بـ GPL مفعّل. لو بتوزّع برنامجك، راجع LGPL/GPL.
4. **حقوق المحتوى**: الأدوات دي بتساعدك تنتج، المسؤولية عن حقوق النص والصوت والصورة عليك.
