#!/usr/bin/env python3
"""اصلاح خودکار و محتاطانهٔ لبه‌های برش، بدون نیاز به فایل اسکن.
  PIN=… PUB=… python3 tools/examfix/autotrim.py COURSE
خروجی در FX_WORK/COURSE/ : trim.json (ورودی apply.py) • trim-N.png (قبل و بعدِ هر مورد کنار هم؛ چندتا را نگاه کن) • trim-ask.txt (موردهایی که خودکار درست نمی‌شوند)
چه چیزهایی را درست می‌کند:
  sliver  تکه‌خطِ باریکی از خط بالا یا پایین که لبهٔ عکس آمده (کمتر از ۵۵٪ ارتفاع یک خط) ← بریده می‌شود
  rule    خط افقی سربرگ یا کادر در اولین یا آخرین نوار عکس ← بریده می‌شود
  tight   خط کاملی که فقط به لبه چسبیده ← ۷ پیکسل حاشیهٔ سفید می‌گیرد
  head    (فقط تایمکس) خط‌های بالای خطِ شماره‌دار که مال سؤال قبل‌اند ← بریده می‌شوند
  dup     تکهٔ یک‌خطی‌ای که همان خط اول سؤال بعد است ← حذف می‌شود
چه چیزهایی را دست نمی‌زند و در trim-ask.txt می‌نویسد: خطی که ۵۵ تا ۸۵ درصدش دیده می‌شود (معلوم نیست مال خود سؤال است یا همسایه)، و خط‌های نقطه‌نقطه (dmg).
این‌ها فقط با برش دوباره از روی اسکن (recut.py) یا بازتایپ درست می‌شوند."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fxlib as fx
import cv2, numpy as np
PADPX = 7


def plan(im, timex_q=False):
    """برمی‌گرداند: (y0, y1, pad_top, pad_bottom, برچسب‌ها، مبهم‌ها)"""
    ink = (im < 150).astype(np.uint8); h, w = ink.shape; B = fx.bands(ink, gap=3, minh=2)
    if not B: return 0, h, 0, 0, [], []
    full = [e - s for s, e in B if 14 <= e - s <= 30]; ref = float(np.median(full)) if full else 20.0
    y0, y1, pt, pb, tags, ask = 0, h, 0, 0, [], []
    dm = fx.damaged(im); hit = lambda s, e: any(a - 8 <= e and s <= b + 8 for a, b in dm)      # نیمهٔ یک خطِ نقطه‌نقطه «تکه‌خط همسایه» نیست؛ دست نزن

    def isrule(s, e):
        cols = np.where(ink[s:e].sum(0) > 0)[0]
        return e - s <= 6 and len(cols) and cols[-1] - cols[0] >= .55 * w and ink[s:e].sum(1).max() >= .8 * (cols[-1] - cols[0] + 1)
    # بالا
    i = 0
    while i < len(B) - 1:
        s, e = B[i]; nxt = B[i + 1][0]
        if isrule(s, e) and s < 40: y0 = max(e + 1, nxt - PADPX); tags.append('rule'); i += 1; continue
        if s <= 1 and ink[:2].sum() >= 12:
            if hit(s, e): ask.append('top'); break
            if e - s <= .55 * ref and nxt - e >= 3: y0 = max(e + 1, nxt - PADPX); tags.append('sliver'); i += 1; continue
            if e - s >= .85 * ref: pt = PADPX; tags.append('tight')
            else: ask.append('top')
        break
    if timex_q:
        sub = im[y0:]; L = fx.text_lines(sub)
        if len(L) >= 2 and L[0][3] < max(l[3] for l in L) - 9:
            k = next(k for k, l in enumerate(L) if l[3] >= max(z[3] for z in L) - 9)
            if k <= 2 and len(L) - k >= 3: y0 = y0 + max(L[k - 1][1] + 1, L[k][0] - PADPX); pt = 0; tags.append('head')
            else: ask.append('start')
    # پایین
    i = len(B) - 1
    while i > 0:
        s, e = B[i]; prv = B[i - 1][1]
        if isrule(s, e) and e > h - 40: y1 = min(s, prv + PADPX); tags.append('rule'); i -= 1; continue
        if e >= h - 1 and ink[-2:].sum() >= 12:
            if hit(s, e): ask.append('bottom'); break
            if e - s <= .55 * ref and s - prv >= 3: y1 = min(s, prv + PADPX); tags.append('sliver'); i -= 1; continue
            if e - s >= .85 * ref: pb = PADPX; tags.append('tight')
            else: ask.append('bottom')
        break
    return int(y0), int(y1), pt, pb, tags, ask


def main(c):
    m, pm, book = fx.load(c); d = fx.wdir(c); ops = []; asks = []; tiles = []
    seq = list(fx.questions(book))
    for a, (s, n, q) in enumerate(seq):
        if fx.typed(q): continue
        op = {'i': q['i']}
        for p, j, x in fx.pieces(q):
            im = fx.dec(x)
            if im is None: continue
            if fx.damaged(im): asks.append(f"{q['i']} {p}{j} dmg")
            y0, y1, pt, pb, tags, ask = plan(im, timex_q=(p == 'q' and j == 0 and s['s'].startswith('تایمکس')))
            for z in ask: asks.append(f"{q['i']} {p}{j} {z}")
            if tags and y1 - y0 >= 14:
                if (y0, y1) != (0, im.shape[0]): op.setdefault('crop', []).append([p, j, y0, y1])
                if pt or pb: op.setdefault('pad', []).append([p, j, pt, pb])
                new = cv2.copyMakeBorder(im[y0:y1], pt, pb, 0, 0, cv2.BORDER_CONSTANT, value=255)
                sh = lambda z: z if z.shape[0] <= 170 else np.vstack([z[:80], np.full((6, z.shape[1]), 140, np.uint8), z[-80:]])
                gap = np.full((8, im.shape[1]), 90, np.uint8); tiles.append((f"{q['i']} {p}{j} {'+'.join(tags)}", np.vstack([sh(im), gap, sh(new)])))
        qs = [fx.dec(x) for x in q.get('q') or []]
        nxt = seq[a + 1][2] if a + 1 < len(seq) and seq[a + 1][0] is s else None
        nim = fx.dec(nxt['q'][0]) if nxt and nxt.get('q') and not fx.typed(nxt) else None
        for j in range(len(qs) - 1, 0, -1):
            if qs[j] is not None and qs[j].shape[0] <= 46 and nim is not None and fx.same_top(qs[j], nim) >= .55:
                op.setdefault('drop', []).append(['q', j]); op['crop'] = [z for z in op.get('crop', []) if z[:2] != ['q', j]]; op['pad'] = [z for z in op.get('pad', []) if z[:2] != ['q', j]]
        op = {k: v for k, v in op.items() if v}
        if len(op) > 1: ops.append(op)
    json.dump(ops, open(os.path.join(d, 'trim.json'), 'w'), ensure_ascii=False)
    open(os.path.join(d, 'trim-ask.txt'), 'w', encoding='utf-8').write('\n'.join(asks) + '\n')
    for f in os.listdir(d):
        if f.startswith('trim-') and f.endswith('.png'): os.remove(os.path.join(d, f))
    for a in range(0, len(tiles), 8): fx.sheet(tiles[a:a + 8], os.path.join(d, f'trim-{a // 8 + 1}.png'))
    from collections import Counter
    print(c, 'سؤال اصلاح‌شدنی:', len(ops), '| برگه‌ها:', (len(tiles) + 7) // 8, '| دست‌نخورده (trim-ask.txt):', dict(Counter(x.split()[-1] for x in asks)))


if __name__ == '__main__': main(sys.argv[1]) if len(sys.argv) > 1 else print(__doc__)
