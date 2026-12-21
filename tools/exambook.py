#!/usr/bin/env python3
"""سازندهٔ کتاب‌های «آزمون هر درس».
  build(book, out)      book={'id','title','key','sets':[{'id','s':منبع,'t':عنوان,'q':[...]}]}
  load(html)            همون book رو از HTML رمزگشایی‌شده برمی‌گردونه تا آزمون جدید بهش اضافه بشه
هر سؤال: i شناسهٔ ثابت (عوض نشه، جواب‌ها به این بسته‌ان) • q,a لیست عکس webp به base64 • k شمارهٔ گزینه از صفر، لیست، یا null
اختیاری: n=1 گزینه‌ها عددی • r=1 نکته از رفرنس حذف شده • note نکتهٔ رفرنس جدید • h,o,x سؤال/گزینه/پاسخ تایپی • old={q,a} یا {h,o,x} نسخهٔ قدیمی
  • ref={t,h} جدول یا الگوریتم مرتبط از کتاب درسی • pw گزینه‌ای که قبلاً غلط زده
book: color رنگ درس • mig=[{k:کلید قدیمی localStorage, p:پیشوند شناسه}] برای انتقال جواب‌های کتابی که توی این یکی ادغام شده
س (s) اسم کوتاه منبع است (تایمکس ۱۴۰۵، کامران احمدی، گودرزی…) و زیرمجموعه‌های کتاب از روی آن ساخته می‌شوند
"""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))


def build(book, out):
    t = open(os.path.join(HERE, 'exambook.html'), encoding='utf-8').read()
    fonts = open(os.path.join(HERE, 'exambook-fonts.css'), encoding='utf-8').read()
    ids = [q['i'] for s in book['sets'] for q in s['q']]
    assert len(ids) == len(set(ids)), 'شناسهٔ تکراری'
    qs, sets = [], []
    for s in book['sets']:
        sets.append({'id': s['id'], 's': s['s'], 't': s['t'], 'st': len(qs), 'n': len(s['q'])})
        qs += s['q']
    bk = json.dumps({'id': book['id'], 'title': book['title'], 'key': book['key'], 'docs': book.get('docs', []), 'mig': book.get('mig', []), 'color': book.get('color', '#2f6f7f'), 'sets': sets, 'q': qs},
                    ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    t = t.replace('/*TITLE*/', book['title']).replace('/*COLOR*/', book.get('color', '#2f6f7f')).replace('/*FONTS*/', fonts).replace('/*BOOK*/', bk)
    open(out, 'w', encoding='utf-8').write(t)
    return len(qs)


def load(html):
    s = open(html, encoding='utf-8').read()
    b = json.loads(re.search(r'const BK=(.*?);\nconst D=', s, re.S).group(1))
    q = b.pop('q')
    b['sets'] = [{'id': x['id'], 's': x['s'], 't': x['t'], 'q': q[x['st']:x['st'] + x['n']]} for x in b['sets']]
    return b
