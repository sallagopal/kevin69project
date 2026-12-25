#!/usr/bin/env python3
"""ایرادیابی یک کتاب «آزمون‌های <درس>»: عکس‌ها، برش‌ها، کلیدها و متن‌های تایپی.
  PIN=… PUB=… python3 tools/examfix/audit.py COURSE            (اول ocr.py را بزن؛ بدون آن فقط کنترل‌های تصویری انجام می‌شود)
خروجی در FX_WORK/COURSE/ :
  audit.json   {شناسه: {کد ایراد: جزئیات}}
  report.txt   خلاصهٔ کوتاه (همین را بخوان)
  sheets/KIND-N.png   برگهٔ نمونهٔ هر نوع ایراد (هر برگه حداکثر ۱۲ تکه؛ فقط چندتا را نگاه کن)
کدها (عکسی): dmg خط نقطه‌نقطه (خط کرسی پاک شده) • cut لبهٔ بالا یا پایینِ برش از وسط خط رد شده • cuts جوهر به لبهٔ راست یا چپ چسبیده • stray تکهٔ یک‌خطیِ اضافه • dup تکه‌ای که بالای سؤال بعد را دوباره آورده
  tail بعد از گزینهٔ «د» هنوز متن هست • twoq دو سؤال در یک عکس • noopt گزینه‌ها پیدا نشد • num شمارهٔ سؤال با جایش نمی‌خواند • nostart خط اولِ عکس خطِ شماره‌دار نیست (بالای عکس چیزی از سؤال قبل مانده یا سرِ سؤال بریده شده)
  key حرف «گزینه X پاسخ صحیح است» با کلید نمی‌خواند • nomark پاسخ این نشانه را ندارد • anum شمارهٔ پاسخ با سؤال نمی‌خواند • tiny/blank/broken عکس خراب
کدها (تایپی): o4 گزینه‌ها چهارتا نیست یا خالی است • k کلید نامعتبر • x0 پاسخ خالی • xk متن پاسخ گزینهٔ دیگری را درست می‌داند • junk تبلیغ/نشانی/نویسهٔ خراب
  img عکس داخل متن باز نمی‌شود • fig از شکل حرف می‌زند ولی عکسی نیست • dupo دو گزینهٔ یکسان • ltr واژهٔ لاتین بدون bdi • split واژهٔ ازهم‌پاشیده"""
import json, os, re, sys
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fxlib as fx
import cv2, numpy as np

JUNK = re.compile(r'kaci\.ir|www\.|https?://|@\w{4,}|تعیین رشته|شرح پاسخ صحیح|\ufffd|[\ue000-\uf8ff]|cid:\d+|۰۲۱[-\s]?\d{6,}|موسسه فرهنگی')
SPLIT = re.compile(r'(?:(?<=\s)|^)(?:[آ-ی]\s){3,}[آ-ی](?=\s|$)')      # «ب ی م ا ر»
LAT = re.compile(r'[A-Za-z][A-Za-z0-9\-+/]{2,}')


def lead_num(t):
    m = re.match(r'^[^\w\d]{0,4}(\d{1,3})\s*[-–—ـ_.)]', fx.norm(t).strip())
    return int(m.group(1)) if m else None


def qtext_checks(txt):
    """از روی متن OCR سؤال: (شماره، شمارش گزینه‌ها، متنِ بعد از «د»)"""
    L = [l.strip() for l in fx.norm(txt).split('\n') if l.strip()]
    cnt = Counter(); last = -1
    for i, l in enumerate(L):
        for m in re.finditer(r'(?:^|\s)\W{0,2}(الف|ب|ج|د)\s?\)', l):
            cnt[m.group(1)] += 1
            if m.group(1) == 'د': last = i
    tail = ' '.join(L[last + 1:]) if last >= 0 else ''
    return (lead_num(L[0]) if L else None), cnt, tail


def typed_checks(q):
    out = {}
    o = q.get('o') or []; k = q.get('k')
    if len(o) != 4 or any(not fx.strip_tags(x).strip() for x in o): out['o4'] = len(o)
    ks = k if isinstance(k, list) else [k]
    if k is None: out['k'] = 'null'
    elif any(not isinstance(z, int) or not 0 <= z < max(len(o), 1) for z in ks): out['k'] = k
    x = fx.strip_tags(q.get('x', '')); h = fx.strip_tags(q.get('h', ''))
    if len(x.strip()) < 12 and '<img' not in q.get('x', ''): out['x0'] = len(x.strip())
    allt = q.get('h', '') + ' '.join(o) + q.get('x', '')
    m = JUNK.search(fx.strip_tags(allt))
    if m: out['junk'] = m.group(0)
    m = SPLIT.search(fx.strip_tags(allt))
    if m: out['split'] = m.group(0)[:30]
    for im in re.findall(r'<img[^>]+src="([^"]+)"', allt):
        if im.startswith('data:') and fx.dec(im) is None: out['img'] = 1
        if not im.startswith('data:'): out['img'] = 'online: ' + im[:60]
    if re.search(r'(شکل|تصویر|نمودار|گرافی|نوار)\s*(زیر|مقابل|روبه‌?رو|فوق)', h) and '<img' not in q.get('h', '') and not q.get('q'): out['fig'] = 1
    no = [re.sub(r'\s+', '', fx.strip_tags(z)) for z in o]
    if len(set(no)) < len(no): out['dupo'] = 1
    if isinstance(k, int):
        ms = re.findall(r'گزینه[ی‌]?\s*[«"(]?\s*(الف|ب|ج|د)\s*[»")]?\s*(?:صحیح|درست|پاسخ)', fx.norm(x))
        ms += re.findall(r'(?:پاسخ|جواب)\s*(?:صحیح)?\s*[:،]?\s*گزینه[ی‌]?\s*[«"(]?\s*(الف|ب|ج|د)', fx.norm(x))
        bad = [z for z in ms if z in fx.LET and fx.LET.index(z) != k]
        if bad: out['xk'] = bad[0]
    bare = re.sub(r'<bdi[^>]*>.*?</bdi>|<span dir="ltr">.*?</span>|<img[^>]*>|<[^>]+>', ' ', allt)
    n = len(LAT.findall(bare))
    if n: out['ltr'] = n
    return out


def main(c):
    m, pm, book = fx.load(c); d = fx.wdir(c); sd = fx.wdir(c, 'sheets')
    for f in os.listdir(sd): os.remove(os.path.join(sd, f))
    of = os.path.join(d, 'ocr.json'); O = json.load(open(of)) if os.path.exists(of) else {}
    A = defaultdict(dict); tiles = defaultdict(list); W = fx.where(book)
    seq = [(s, n, q) for s, n, q in fx.questions(book)]
    per = defaultdict(list)
    for a, (s, n, q) in enumerate(seq):
        i = q['i']
        if fx.typed(q):
            r = typed_checks(q)
            if r: A[i].update(r)
            continue
        if not q.get('q') or not q.get('a'): A[i]['broken'] = 'بدون عکس سؤال یا پاسخ'
        ims = {}
        for p, j, x in fx.pieces(q):
            im = fx.dec(x); ims[(p, j)] = im
            if im is None: A[i]['broken'] = f'{p}{j}'; continue
            if im.shape[0] < 14 or im.shape[1] < 40: A[i].setdefault('tiny', []).append(f'{p}{j}')
            if (im < 150).sum() < 40: A[i].setdefault('blank', []).append(f'{p}{j}'); continue
            dm = fx.damaged(im)
            if dm:
                A[i].setdefault('dmg', []).append([p, j, len(dm)])
                y0, y1 = dm[0]; tiles['dmg'].append((f'{i} {p}{j}', im[max(0, y0 - 26):y1 + 30]))
            for side in fx.side_cut(im):
                A[i].setdefault('cuts', []).append([p, j, side]); tiles['cuts'].append((f'{i} {p}{j} {side}', im[:, -260:] if side == 'right' else im[:, :260]))
            ec = fx.edge_cut(im)
            for side, (y0, y1) in ec.items():
                A[i].setdefault('cut', []).append([p, j, side])
                tiles['cut'].append((f'{i} {p}{j} {side}', im[:70] if side == 'top' else im[-70:]))
        if ims.get(('q', 0)) is not None and not fx.starts_ok(ims[('q', 0)]):
            A[i]['nostart'] = 1; tiles['nostart'].append((i, ims[('q', 0)][:110]))
        qs = [(j, ims[('q', j)]) for j in range(len(q.get('q') or [])) if ims.get(('q', j)) is not None]
        nxt = seq[a + 1][2] if a + 1 < len(seq) and seq[a + 1][0] is s else None
        nim = fx.dec(nxt['q'][0]) if nxt and nxt.get('q') and not fx.typed(nxt) else None
        for j, im in qs[1:]:
            if im.shape[0] <= 46:
                sc = fx.same_top(im, nim) if nim is not None else 0
                A[i].setdefault('dup' if sc >= .55 else 'stray', []).append([j, round(sc, 2)])
                t = [im] + ([nim[:60]] if nim is not None else [])
                wd = max(x.shape[1] for x in t)
                tiles['dup' if sc >= .55 else 'stray'].append((f'{i} q{j} sc={sc:.2f}', np.vstack([cv2.copyMakeBorder(x, 0, 3, 0, wd - x.shape[1], cv2.BORDER_CONSTANT, value=180) for x in t])))
        if i in O:
            qt = '\n'.join(O[i].get('q', [])); at = '\n'.join(O[i].get('a', []))
            num, cnt, tail = qtext_checks(qt)
            per[s['id']].append((i, n, num, lead_num(at), bool(fx.MARK.search(fx.norm(at)))))
            dm = 'dmg' in A.get(i, {})
            if any(v >= 2 for v in cnt.values()) and sum(cnt.values()) >= 6:
                A[i]['twoq'] = dict(cnt); tiles['twoq'].append((i, qs[0][1][:260]))
            elif not (cnt['ب'] or cnt['ج'] or cnt['د']) and not dm:
                A[i]['noopt'] = 1; tiles['noopt'].append((i, qs[-1][1][-150:]))
            if len(re.sub(r'[^آ-یa-zA-Z]', '', tail)) >= 14 and 'dup' not in A.get(i, {}) and 'stray' not in A.get(i, {}):
                A[i]['tail'] = tail[:60]; tiles['tail'].append((i, qs[-1][1][-110:]))
            mk = fx.MARK.findall(fx.norm(at)); k = q.get('k')
            if mk and isinstance(k, int) and mk[-1] in fx.LET and fx.LET.index(mk[-1]) != k:
                A[i]['key'] = f'کلید {fx.LET[k]}، متن پاسخ {mk[-1]}'
                la = [ims[('a', j)] for j in range(len(q['a'])) if ims.get(('a', j)) is not None]
                if la: tiles['key'].append((f'{i} k={k}', la[-1][-60:]))
    # کنترل‌های نسبی هر سِت: شماره‌ها و نشانهٔ پاسخ
    for sid, L in per.items():
        offs = Counter(num - n for i, n, num, an, mk in L if num is not None)
        if offs and offs.most_common(1)[0][1] >= .4 * len(L):
            off = offs.most_common(1)[0][0]
            for i, n, num, an, mk in L:
                q = next(q for s, nn, q in seq if q['i'] == i)
                top = fx.dec(q['q'][0])
                if num is not None and num - n != off and 1 <= abs(num - n - off) <= 3: A[i]['num'] = f'جای {n}، شمارهٔ خوانده‌شده {num}'; tiles['num'].append((f'{i} n={n} read={num}', top[:60] if top is not None else None))
        aoffs = Counter(an - n for i, n, num, an, mk in L if an is not None)
        if aoffs and aoffs.most_common(1)[0][1] >= .4 * len(L):
            off = aoffs.most_common(1)[0][0]
            for i, n, num, an, mk in L:
                if an is not None and an - n != off and 1 <= abs(an - n - off) <= 3: A[i]['anum'] = f'جای {n}، شمارهٔ پاسخ {an}'
        if sum(1 for x in L if x[4]) >= .6 * len(L):
            for i, n, num, an, mk in L:
                if not mk and not any(z[0] == 'a' for z in A.get(i, {}).get('dmg', [])):
                    A[i]['nomark'] = 1
                    q = next(q for s, nn, q in seq if q['i'] == i); la = fx.dec(q['a'][-1])
                    tiles['nomark'].append((i, la[-70:] if la is not None else None))
    A = {i: v for i, v in A.items() if v}
    json.dump(A, open(os.path.join(d, 'audit.json'), 'w'), ensure_ascii=False, indent=0)
    kinds = Counter(k for v in A.values() for k in v)
    R = [f'ایرادیابی «{book["title"]}» — {len(seq)} سؤال، {len(A)} سؤال ایراددار', '']
    by = defaultdict(Counter)
    for s, n, q in seq:
        for k in A.get(q['i'], {}): by[k][s['s']] += 1
    for k, v in kinds.most_common():
        R.append(f'## {k}: {v}   ' + '، '.join(f'{a} {b}' for a, b in by[k].items()))
        ids = [i for i in A if k in A[i]]
        for i in ids[:400]:
            det = A[i][k]; R.append(f'  {i}  [{W[i]}]' + ('' if det in (1, True) else f'  {json.dumps(det, ensure_ascii=False)}'))
    open(os.path.join(d, 'report.txt'), 'w', encoding='utf-8').write('\n'.join(R) + '\n')
    for k, T in tiles.items():
        for a in range(0, len(T), 12): fx.sheet(T[a:a + 12], os.path.join(sd, f'{k}-{a // 12 + 1}.png'))
    print(R[0]); print('  '.join(f'{k}:{v}' for k, v in kinds.most_common())); print('گزارش:', os.path.join(d, 'report.txt'), '| برگه‌ها:', sd)


if __name__ == '__main__': main(sys.argv[1]) if len(sys.argv) > 1 else print(__doc__)
