# الخطوط

حط هنا ملف الخط العربي اللي هيتكتب بيه النص على الصور.

## إيه الخط اللي تنزّله؟

**Noto Naskh Arabic** (الأشهر والأوضح للعربي)، ترخيصه SIL Open Font License 1.1 ومجاني للاستخدام التجاري:

- من Google Fonts: https://fonts.google.com/noto/specimen/Noto+Naskh+Arabic
  دوس **Download family** وفك الضغط.
- أو من المستودع الرسمي: https://github.com/notofonts/arabic

حط الملف هنا بالاسم ده:

```
assets/fonts/NotoNaskhArabic-Regular.ttf
```

أي ملف `.ttf` أو `.otf` في المجلد ده السكربتات بتلاقيه لوحدها.

## لو مش عايز تنزّل حاجة

على ويندوز فيه خطوط عربية جاهزة في النظام، والسكربتات بتستخدم **Tahoma** تلقائيًا لو مفيش خط في المجلد. تقدر كمان تحدد الخط بنفسك:

```
python Workflows/03_ad_images/make_ad_images.py --font "C:/Windows/Fonts/tahoma.ttf"
```

## ملاحظة عن الترخيص

الخطوط مش محفوظة في المستودع (عشان حجمها وترخيصها). لما تحط خط هنا، تأكد إن ترخيصه بيسمح بالاستخدام اللي أنت عايزه.
