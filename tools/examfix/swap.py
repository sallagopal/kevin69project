#!/usr/bin/env python3
"""جایگزینی عکس‌های یک منبعِ اسکنی با برش تازه از روی خود فایل اسکن؛ شناسه‌ها، کلیدها، نکته‌ها و جواب‌های ذخیره‌شدهٔ کاربرها دست نمی‌خورند.
  PIN=… PUB=… python3 tools/examfix/swap.py COURSE built.pkl FIRST_SET_ID [--dry] [--force]
built.pkl خروجی tx_build.py است: فهرست آزمون‌ها، هر آزمون فهرست {q:[webp], a:[webp], k}. آزمون‌ها به ترتیب روی سِت‌های کتاب می‌نشینند، از FIRST_SET_ID به بعد
(مثلاً tx-obgyn-e0 برای فایل مامایی و tx-obgyn-e10 برای فایل زنان).
قبل از جایگزینی سه چیز کنترل می‌شود و اگر نخواند کار متوقف می‌شود: ۱) تعداد سؤال هر آزمون ۲) کلید هر سؤال (اگر برش تازه کلید داشته باشد؛ خروجی recut.py ندارد و کلید کتاب می‌ماند) ۳) شباهت تصویری عکس قدیم و جدیدِ همان سؤال
(یک نوار از وسط عکس قدیمی در عکس جدید جست‌وجو می‌شود). سؤالی که h دارد (بازنویسی‌شده) عکس تازه‌اش در old می‌نشیند."""
import json, os, pickle, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fxlib as fx
import cv2, numpy as np


def sim(old, new):
    """شباهت دو عکس یک سؤال: از هر خطِ عکس قدیمی یک تکهٔ باریک (که کجی صفحه خرابش نکند) در عکس جدید جست‌وجو می‌شود و میانه گرفته می‌شود.
    روی ۳۵۰ سؤال زنان: همان سؤال ۰٫۶۷ تا ۱، سؤال دیگر حداکثر ۰٫۶۰"""
    if old is None or new is None: return 0.0
    ink = old < 150; r = []
    for s, e, _, _ in fx.text_lines(old)[:6]:
        if e - s > 34: continue
        x1 = int(np.where(ink[s:e].sum(0) > 0)[0][-1]) - 25; t = old[max(0, s - 1):e + 1, max(0, x1 - 130):max(0, x1)]
        if t.shape[1] < 60 or new.shape[0] < t.shape[0] or new.shape[1] < t.shape[1]: continue
        r.append(float(cv2.matchTemplate(new, t, cv2.TM_CCOEFF_NORMED).max()))
    return float(np.median(r)) if r else 0.0


def main(c, f, first, dry=False, force=False):
    B = pickle.load(open(f, 'rb')); m, pm, book = fx.load(c)
    ids = [s['id'] for s in book['sets']]; assert first in ids, f'سِت {first} در کتاب نیست'
    S = book['sets'][ids.index(first):ids.index(first) + len(B)]; assert len(S) == len(B), 'تعداد آزمون‌ها بیشتر از سِت‌های کتاب است'
    bad = []; low = []; n = 0
    for s, e in zip(S, B):
        if len(s['q']) != len(e): bad.append(f"{s['id']} ({s['t']}): کتاب {len(s['q'])} سؤال، برش تازه {len(e)}"); continue
        for q, z in zip(s['q'], e):
            if z.get('k') is not None and q.get('k') != z['k']: bad.append(f"{q['i']}: کلید کتاب {q.get('k')}، برش تازه {z['k']}")
            oq = (q.get('old') or {}).get('q') if fx.typed(q) else q.get('q')
            sc = sim(fx.dec(oq[0]) if oq else None, np.vstack([np.pad(x, ((0, 0), (max(0, 900 - x.shape[1]), 0)), constant_values=255)[:, -900:] for x in map(fx.dec, z['q'])]))
            if sc < .63: low.append((q['i'], round(sc, 2)))
            n += 1
    print(f'{n} سؤال در {len(S)} آزمون | ناهمخوانی شمارش/کلید: {len(bad)} | شباهت کم: {len(low)}')
    for x in bad[:30]: print('  ✘', x)
    print('  شباهت کم (شاید سؤال جابه‌جا شده؛ چندتا را کنار هم نگاه کن):', low[:40])
    if bad or (len(low) > max(3, .05 * n) and not force): return print('متوقف شد. اول برش را درست کن (یا اگر شباهت‌های کم را دیده‌ای و درست‌اند: --force).')
    if dry: return print('فقط کنترل شد')
    import test as T
    if not os.path.exists(os.path.join(fx.wdir(c), 'before.json')): T.snap(c)
    for s, e in zip(S, B):
        for q, z in zip(s['q'], e):
            if fx.typed(q) and 'old' in q and 'q' in q['old']: q['old'] = {'q': z['q'], 'a': z['a']}
            elif not fx.typed(q): q['q'], q['a'] = z['q'], z['a']
    fx.save(m, pm, book); print('جایگزین و منتشر شد. حالا audit.py و test.py را دوباره بزن.')


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    main(a[0], a[1], a[2], '--dry' in sys.argv, '--force' in sys.argv) if len(a) == 3 else print(__doc__)
