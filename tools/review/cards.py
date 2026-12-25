#!/usr/bin/env python3
"""فهرست کارت‌های صفحهٔ انتخاب را از فایل‌های متنیِ فصل‌ها می‌سازد (ورودیِ choose.py). هر فصل یک فایل و یک تب است.
  python3 tools/review/cards.py OUT.json 'عنوان صفحه' 'برچسب کپی (نسخهٔ ۱)' کلید-ذخیره تعداد-خونه‌های-فعلی-صف c9.txt c10.txt …
شکل هر فایل فصل (هر خط یکی از این‌ها):
  #کلید|اسم تب|یک خط توضیح          (یک بار، اول فایل؛ مثل #c10|فصل ۱۰|…)
  ##مبحث ۱ و ۲: …                    (دسته؛ اسم تب خودکار جلویش می‌آید)
  @تیتر مبحث|از کجا آمده             (مثل «جدول ۱۰-۲ و دام»)
  1|سؤال کامل با اسم بیماری؟|جواب، یک جملهٔ کامل.    (۱ یعنی پیشنهاد ✓ و ۰ یعنی مرزی)
هر خط کارت فقط یک نکته است. شناسه‌ها به ترتیب فایل‌ها «ن۱»، «ن۲»… می‌شوند؛ پس اگر صفحه‌ای قبلاً دست او بوده، فایل‌های قبلی دست نخورند و فایل تازه ته فهرست بیاید (با همان کلید ذخیره، انتخاب‌های قبلی‌اش می‌ماند).
خطاها: سؤال بدون «؟»، جواب بدون نقطه، متن تکراری، جمله‌ای که با کلمهٔ لاتین شروع یا تمام می‌شود (ترتیب نمایش به هم می‌ریزد)، و معادل فارسیِ اصطلاح استاندارد.
اصطلاح و مخفف استاندارد انگلیسی (ESWL، PCNL، MRI…) همان انگلیسی می‌ماند و وسط جمله می‌نشیند؛ برای رد شدن از خطای «لاتین در لبه» جمله را جابه‌جا کن، اصطلاح را فارسی نکن (حرف خودش؛ فهرست: terms.py)."""
import json,os,re,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from terms import fa_terms
out,title,label,key,base,*files=sys.argv[1:]
fa=lambda s:str(s).translate(str.maketrans('0123456789','۰۱۲۳۴۵۶۷۸۹'))
secs=[];items=[];bad=[]
for f in files:
    sec=tab=grp=top=note=None
    for l in open(f,encoding='utf8').read().split('\n'):
        if not l.strip(): continue
        if l.startswith('##'): grp=tab+'، '+l[2:]
        elif l.startswith('#'): sec,tab,d=l[1:].split('|'); secs.append([sec,tab,d])
        elif l.startswith('@'): top,note=l[1:].split('|')
        else:
            a=l.split('|')
            if len(a)!=3 or a[0] not in ('0','1') or not (sec and grp and top): bad.append('شکل خط: '+l[:70]); continue
            for x in a[1:]:
                y=x.strip().rstrip('.؟?!')
                if re.match(r'[A-Za-z]',y) or re.search(r'[A-Za-z]$',y) or re.search(r'[A-Za-z][،؛:]',x): bad.append('لاتین در لبهٔ جمله (اصطلاح را نگه دار و وسط جمله ببر): '+x[:90])
            if not a[1].endswith('؟') or not a[2].endswith('.'): bad.append('پایان جمله: '+l[:70])
            bad+=['معادل فارسی: '+m+' ('+a[1][:50]+')' for m in fa_terms(a[1]+' '+a[2])]
            items.append(dict(id=f'ن{len(items)+1}',sec=sec,group=grp,topic=top,q=a[1],text=a[2],note=note,src='',pre=int(a[0])))
for k in ('q','text'):
    L=[x[k] for x in items]; bad+=['تکراری: '+t[:80] for t in set(L) if L.count(t)>1]
if bad: sys.exit('\n'.join(bad))
json.dump(dict(title=title,label=label,key=key,base=int(base),secs=secs,items=items),open(out,'w',encoding='utf8'),ensure_ascii=False,indent=1)
for s in secs: print(s[1],fa(sum(x['sec']==s[0] for x in items)),'کارت،',fa(sum(x['sec']==s[0] and x['pre'] for x in items)),'✓')
print('جمع',fa(len(items)),'کارت،',fa(sum(x['pre'] for x in items)),'✓')
