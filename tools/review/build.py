#!/usr/bin/env python3
"""صفحهٔ بازبینی نکته‌های رمز (پیشنهاد، انتخاب Salla، «کپی نتیجه»). قالب: page.html
  python3 tools/review/build.py ITEMS.json OUT/index.html "عنوان صفحه" کلید-ذخیره [GROUPS.json]
هر مورد: {"id","g":"مبحث","x":"متن نکته، جملهٔ کامل","w":"دلیل کوتاه","d":1|0 (پیشنهاد),"k":"h هایلایت خودش | n تازه | r برگرده | f جمع بشه"}
هر نکته دکمهٔ «ویرایش» دارد (خواستهٔ Salla). در متن کپی‌شده، نکتهٔ ویرایش‌شده با «(ویرایش خودم)» می‌آید و متنِ او جای متن اول می‌نشیند؛ نکتهٔ ماندنی صف که ویرایش شده در بخش «توی صف بمونه، ولی با این متن تازه» است.
کلید ذخیره برای هر صفحهٔ تازه باید تازه باشد (مثل patho-review-2) تا انتخاب‌های صفحهٔ قبل قاطی نشود.
GROUPS.json (اختیاری): برای صفی که هنوز رمزی ندارد؛ بخش‌های d حذف، e اصلاح، n تازه، q بقیهٔ صف با برچسب خودشان (نمونه: tools/review/groups-queue.json)."""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); src, out, title, key = sys.argv[1:5]; X = json.load(open(sys.argv[5], encoding='utf8')) if len(sys.argv) > 5 else None
D = json.load(open(src, encoding='utf8')); ids = [x['id'] for x in D]
assert len(ids) == len(set(ids)), 'شناسهٔ تکراری'; assert all(x['k'] in (X or 'hnrf') and x['x'] and x['g'] for x in D)
s = open(H + '/page.html', encoding='utf8').read()
for a, b in (('__FONTS__', open(H + '/../rambook-fonts.css', encoding='utf8').read()), ('__TITLE__', title), ('__GROUPS__', json.dumps(X, ensure_ascii=False)), ('__KEY__', key), ('__DATA__', json.dumps(D, ensure_ascii=False).replace('</', '<\\/'))): s = s.replace(a, b)
os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); open(out, 'w', encoding='utf8').write(s); print(len(D), 'نکته،', sum(x['d'] for x in D), 'پیشنهاد روشن')
