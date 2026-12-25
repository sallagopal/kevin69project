#!/usr/bin/env python3
"""اعمال اصلاح‌ها روی یک کتاب آزمون و انتشار آن (نسخهٔ سلا، مهران و exams/ با هم).
  PIN=… PUB=… python3 tools/examfix/apply.py COURSE fixes.json [--dry]
fixes.json فهرستی از این‌هاست (شناسهٔ سؤال هیچ‌وقت عوض نمی‌شود):
  {"i":شناسه, "drop":[["q",1]]}                    تکه‌عکس اضافه حذف شود (بخش q یا a، شمارهٔ تکه از صفر)
  {"i":…, "crop":[["q",0,y0,y1]]}                  از تکه فقط ردیف‌های y0 تا y1 بماند (برای برداشتن تکه‌خطِ همسایه از بالا یا پایین)
  {"i":…, "pad":[["q",0,7,0]]}                      حاشیهٔ سفید بالا و پایین (پیکسل) به تکه اضافه شود
  {"i":…, "img":[["a",0,"مسیر.png"]]}               تکه با یک عکس تازه (هم‌اندازهٔ نهایی) عوض شود؛ شمارهٔ برابر با تعداد تکه‌ها یعنی «به آخر اضافه کن»
  {"i":…, "rewrite":{"h":…,"o":[۴ گزینه],"x":…}}    بازنویسی بر اساس رفرنس جدید؛ نسخهٔ فعلی خودکار در old می‌ماند. جای گزینهٔ درست عوض نشود.
  {"i":…, "retype":{"h":…,"o":[…],"x":…}}           فقط وقتی عکس خراب است و منبع اسکن در دست نیست: متن تایپی جای عکس می‌نشیند و عکس در old می‌ماند
  {"i":…, "set":{"note":"…"}}  /  {"i":…, "set":{"r":1}}  /  {"i":…, "set":{"k":2}}  /  {"i":…, "del":["note"]}
متن‌های تازه: جملهٔ کامل، رقم فارسی، واژهٔ لاتین داخل <bdi dir="ltr">…</bdi>. بعد از اجرا: test.py را بزن، بعد commit و push."""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fxlib as fx
import cv2


def main(c, f, dry=False):
    F = json.load(open(f, encoding='utf-8')); m, pm, book = fx.load(c)
    Q = {q['i']: q for s, n, q in fx.questions(book)}; log = []
    for op in F:
        i = op['i']; assert i in Q, f'شناسه نیست: {i}'
        q = Q[i]; did = []
        for p, j, y0, y1 in op.get('crop', []):
            im = fx.dec(q[p][j]); assert im is not None and 0 <= y0 < y1 <= im.shape[0], f'{i}: برش بیرون از عکس'
            q[p][j] = fx.enc(im[y0:y1], q[p][j]); did.append(f'crop {p}{j}')
        for p, j, top, bot in op.get('pad', []):
            im = fx.dec(q[p][j]); q[p][j] = fx.enc(cv2.copyMakeBorder(im, top, bot, 0, 0, cv2.BORDER_CONSTANT, value=255), q[p][j]); did.append(f'pad {p}{j}')
        for p, j, path in op.get('img', []):
            im = cv2.imread(path, 0); assert im is not None, f'{i}: عکس باز نشد {path}'
            q.setdefault(p, [])
            if j == len(q[p]): q[p].append(fx.enc(im, q[p][0] if q[p] else None))
            else: q[p][j] = fx.enc(im, q[p][j])
            did.append(f'img {p}{j}')
        for p, j in sorted(op.get('drop', []), key=lambda z: -z[1]):
            assert len(q[p]) > 1, f'{i}: تنها تکهٔ {p} را نمی‌شود حذف کرد'
            del q[p][j]; did.append(f'drop {p}{j}')
        for kind in ('rewrite', 'retype'):
            if kind not in op: continue
            r = op[kind]; assert len(r.get('o', [])) == 4 and r.get('h') and r.get('x'), f'{i}: h و ۴ گزینه و x لازم است'
            if 'old' not in q: q['old'] = {z: q[z] for z in ('h', 'o', 'x')} if fx.typed(q) else {'q': q.get('q', []), 'a': q.get('a', [])}
            if not fx.typed(q): q['q'], q['a'] = [], []
            q.update(h=r['h'], o=r['o'], x=r['x'])
            if kind == 'retype': q['rt'] = 1      # بازتایپ به خاطر خرابی عکس، نه تغییر رفرنس
            did.append(kind)
        for k, v in op.get('set', {}).items():
            assert k in ('note', 'r', 'k', 'n', 'ref', 'h', 'o', 'x'), f'{i}: فیلد ناشناخته {k}'
            q[k] = v; did.append(f'set {k}')
        for k in op.get('del', []):
            assert k in ('note', 'r', 'ref', 'old', 'rt'), f'{i}: {k} را نمی‌شود برداشت'
            q.pop(k, None); did.append(f'del {k}')
        log.append([i, did])
    for i, did in log: print(i, '←', '، '.join(did))
    print(len(log), 'سؤال')
    if dry: return print('فقط کنترل شد؛ چیزی منتشر نشد')
    import test as T
    if not os.path.exists(os.path.join(fx.wdir(c), 'before.json')): T.snap(c)      # اثر انگشت کتاب قبل از اولین اصلاح
    fx.save(m, pm, book)
    lf = os.path.join(fx.wdir(c), 'applied.json'); L = json.load(open(lf)) if os.path.exists(lf) else []
    L.append({'t': time.strftime('%Y-%m-%d %H:%M'), 'file': os.path.basename(f), 'ops': log}); json.dump(L, open(lf, 'w'), ensure_ascii=False, indent=1)
    print('منتشر شد. حالا: python3 tools/examfix/test.py', c, ' و بعد commit و push')


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if x != '--dry']
    main(a[0], a[1], '--dry' in sys.argv) if len(a) == 2 else print(__doc__)
