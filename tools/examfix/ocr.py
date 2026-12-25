#!/usr/bin/env python3
"""متن خام سؤال‌های عکسی یک درس (برای کنترل شماره و گزینه و کلید، و برای تطبیق با تغییرات رفرنس).
  PIN=… PUB=… python3 tools/examfix/ocr.py COURSE [SOURCE_PREFIX]
خروجی: FX_WORK/COURSE/ocr.json  = {شناسه: {"q":[متن هر تکه], "a":[…]}} (سؤال تایپی: "hx" = متن عکس‌های داخل سؤال و پاسخ) ؛ فقط تکه‌هایی که عوض شده‌اند دوباره خوانده می‌شوند.
حدود ۱ ثانیه برای هر تکه با ۲ هسته؛ برای کتاب بزرگ در پس‌زمینه اجرا کن."""
import hashlib, json, os, re, sys
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fxlib as fx


def one(a):
    key, x = a
    im = fx.dec(x)
    return key, (fx.ocr(im) if im is not None else '')


def main(c, pre=''):
    m, pm, book = fx.load(c); d = fx.wdir(c); f = os.path.join(d, 'ocr.json'); cf = os.path.join(d, 'ocr-cache.json')
    cache = json.load(open(cf)) if os.path.exists(cf) else {}
    jobs = {}; idx = {}
    for s, n, q in fx.questions(book):
        if not s['s'].startswith(pre): continue
        P = list(fx.pieces(q))
        if fx.typed(q):      # عکس‌های داخل متن تایپی (جدول و الگوریتم پاسخ) هم خوانده می‌شوند: بخش 'hx'
            P = [('hx', j, u) for j, u in enumerate(re.findall(r'<img[^>]+src="(data:[^"]+)"', q.get('h', '') + ''.join(q.get('o', [])) + q.get('x', '')))]
        for p, j, x in P:
            k = hashlib.md5(x.encode()).hexdigest(); idx.setdefault(q['i'], {}).setdefault(p, []).append(k)
            if k not in cache: jobs[k] = x
    print(c, 'تکه:', sum(len(v) for i in idx.values() for v in i.values()), 'خواندنی:', len(jobs), flush=True)
    with ProcessPoolExecutor(2) as ex:
        for n, (k, t) in enumerate(ex.map(one, jobs.items(), chunksize=4), 1):
            cache[k] = t
            if n % 200 == 0: json.dump(cache, open(cf, 'w'), ensure_ascii=False); print(n, flush=True)
    json.dump(cache, open(cf, 'w'), ensure_ascii=False)
    json.dump({i: {p: [cache[k] for k in ks] for p, ks in v.items()} for i, v in idx.items()}, open(f, 'w'), ensure_ascii=False)
    print('نوشته شد:', f)


if __name__ == '__main__': main(*sys.argv[1:3]) if len(sys.argv) > 1 else print(__doc__)
