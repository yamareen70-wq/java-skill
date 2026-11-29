# دليل تشغيل المهارة V3

1. فك الضغط، ثم ثبّت Python 3.10+ وJDK 17 وAndroid SDK 35 وGit. لا تستخدم JDK 21 مع سياسة الإصدار الحالي.
2. افتح الطرفية داخل مجلد المهارة:

```powershell
python skill.py doctor
python skill.py create MyApp --package com.example.myapp
git -C MyApp init
python skill.py install --project MyApp
python MyApp/tools/bootstrap_wrapper.py
```

يحتاج الأمر الأخير إلى اتصال بالإنترنت لتنزيل Wrapper الرسمي ذي البصمة المحددة. لا يوجد ملف JAR داخل ZIP. إذا كان لديك الملف الموثوق استخدم `--source PATH`.

3. افتح MyApp في الوكيل البرمجي وفعّل Hooks الخاصة بالمشروع بعد مراجعتها. قبل التعديل يقرأ الوكيل `AGENTS.md` والمهارة المثبتة. احتفظ بمجلد المهارة في مسار ثابت قابل للكتابة، وراجع صلاحياتها.
4. سجّل المتطلبات والاختبارات والمراجعة الفعلية. لإجراء فحص التسليم:

```powershell
python skill.py finalize --project MyApp
python skill.py verify --project MyApp
```

لا يُسمح بنجاح بوابة التسليم دون جهاز/محاكي للاختبارات التي تتطلب Android. لا تستعمل بيانات الاختبارات التجريبية لتسليم تطبيق حقيقي.

## أوامر إضافية

- `python skill.py test`: اختبارات المهارة المحلية.
- `python skill.py memory --project MyApp show`: ذاكرة المشروع.
- `python skill.py preferences --project MyApp show`: التفضيلات.
- `python skill.py components --list`: القوالب الاختيارية.
- `python skill.py dependencies --online`: استعلام إصدارات Material (لا يحدث تلقائياً).
- `python skill.py migrate plan --project MyApp`: خطة دمج آمنة دون تعديل المشروع.

راجع `references/autonomous.md` و`VALIDATION.md` للقيود والتفاصيل. لتأكيد البناء فعلياً ارفع المهارة إلى مستودع تملكه وتفعّل فيه Actions؛ شغّل Workflow `Skill verification and Android smoke`. حماية الفرع وCODEOWNERS تحتاج إعداد مالك المستودع. لم تُرفع هذه الحزمة إلى أي مستودع ولم يُشغّل CI بعد.

## V3.1: توليد تقارير الجودة وفهرس الدوال

```bash
python skill.py coverage --project MyApp
python skill.py mutation --project MyApp
python skill.py api --project MyApp methods --owner com.google.android.material.button.MaterialButton --query setIcon
```

شغّل بوابة `aar` أولاً من المشروع لتوليد فهرس المكتبات الفعلية. تقارير JaCoCo وPIT موجودة في `app/build/reports/skill/`. عدّل نطاق PIT إلى منطق تطبيقك القابل للاختبار على JVM في `quality/test-quality.json`؛ الحد الافتراضي 60% لنطاق AppPalette فقط. تغطية JaCoCo تقاس للتطبيق دون المكونات المولدة، لكن الحد الافتراضي 0% لإنشاء خط أساس؛ اضبط حدًا مناسبًا بعد القياس. لا تُخفّض العتبات أو تُضيّق النطاق دون مراجعة. يتطلب التنفيذ Gradle Wrapper وJDK 17 وAndroid SDK والاتصال بمستودعات المكتبات.
