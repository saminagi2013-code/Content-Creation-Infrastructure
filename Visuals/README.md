# Visuals: صور، إزالة خلفية، معالجة

## الأدوات

| الأداة | الوظيفة | الترخيص | أمر التثبيت | المستودع |
|---|---|---|---|---|
| ComfyUI | توليد صور بموديلات Stable Diffusion بواجهة عُقد بسيطة | GPL-3.0 | `git clone https://github.com/Comfy-Org/ComfyUI && cd ComfyUI && pip install -r requirements.txt` | https://github.com/Comfy-Org/ComfyUI |
| Stable Diffusion WebUI | واجهة ويب كاملة لتوليد الصور، الأسهل للمبتدئ | AGPL-3.0 | `git clone https://github.com/AUTOMATIC1111/stable-diffusion-webui` | https://github.com/AUTOMATIC1111/stable-diffusion-webui |
| diffusers | مكتبة بايثون لتوليد الصور من الكود | Apache-2.0 | `pip install diffusers transformers accelerate torch` | https://github.com/huggingface/diffusers |
| rembg | إزالة خلفية الصورة في أمر واحد | MIT | `pip install "rembg[cpu,cli]"` | https://github.com/danielgatis/rembg |
| Pillow | قص وتحجيم وكتابة نص على الصور من بايثون | MIT-CMU | `pip install pillow` | https://github.com/python-pillow/Pillow |
| ImageMagick | معالجة صور بالجملة من سطر الأوامر | ImageMagick License | `winget install --id ImageMagick.ImageMagick -e` | https://github.com/ImageMagick/ImageMagick |

## قبل ما تبدأ: محتاج كارت شاشة؟

توليد الصور بموديلات كبيرة محتاج كارت شاشة (GPU) بذاكرة 4 جيجا أو أكتر عشان يبقى عملي.
من غير كارت شاشة بيشتغل على المعالج بس بيبقى بطيء جدًا (دقايق للصورة الواحدة).

الأدوات التانية في المجلد (rembg و Pillow و ImageMagick) مش محتاجة كارت شاشة خالص.

## أمثلة استخدام

### ComfyUI

```
git clone https://github.com/Comfy-Org/ComfyUI
cd ComfyUI
pip install -r requirements.txt
python main.py
```

بعدها افتح المتصفح على `http://127.0.0.1:8188`. الموديل الأساسي (checkpoint) بتنزّله وتحطه في مجلد `models/checkpoints`.

### Stable Diffusion WebUI

```
git clone https://github.com/AUTOMATIC1111/stable-diffusion-webui
cd stable-diffusion-webui
```

على ويندوز دوس دبل كليك على `webui-user.bat`. أول تشغيل بياخد وقت لأنه بينزّل مكتبات.

### diffusers (من الكود)

```
python -c "from diffusers import AutoPipelineForText2Image; p=AutoPipelineForText2Image.from_pretrained('stabilityai/sd-turbo'); p('a cat sitting on a chair').images[0].save('cat.png')"
```

أول تشغيل بينزّل الموديل (~2 جيجا). غيّر اسم الموديل لأي موديل تاني من Hugging Face.

### rembg (إزالة الخلفية)

```
rembg i photo.jpg out.png
```

أول مرة بينزّل موديل صغير (~170 ميجا). بيشتغل على المعالج عادي.

### Pillow (معالجة صور من بايثون)

```
python -c "from PIL import Image; im=Image.open('in.jpg'); im.resize((1080,1080)).save('out.jpg')"
```

### ImageMagick (معالجة بالجملة)

```
magick in.jpg -resize 1080x1080^ -gravity center -extent 1080x1080 out.jpg
```

الأمر ده بيعمل قص مربع 1080x1080 من نص الصورة. ولمعالجة مجلد كامل:

```
magick mogrify -resize 1080x1080^ -gravity center -extent 1080x1080 -path out/ *.jpg
```

## سكربت جاهز

`Workflows/03_ad_images/make_ad_images.py` بيرسم نص عربي على دفعة صور بخط عربي مظبوط (بيعالج الحروف المتصلة والاتجاه)، وبيطلع صور إعلانية جاهزة.
