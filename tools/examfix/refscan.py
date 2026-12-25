#!/usr/bin/env python3
"""جست‌وجوی هدف‌دار در متن سؤال‌ها برای تطبیق با تغییرات رفرنس (سؤال تایپی: خود متن؛ سؤال عکسی: متن OCR از ocr.py).
  PIN=… PUB=… python3 tools/examfix/refscan.py COURSE build              متن همهٔ سؤال‌ها را در FX_WORK/COURSE/texts.json می‌سازد
  python3 tools/examfix/refscan.py COURSE find 'الگو۱' ['الگو۲' …]        هر الگو regex است؛ برای هر سؤال یک خط: کجاست، کلید، تکهٔ متن دور و بر
      FX_SRC='کامران|ارتقا' فقط منبع‌هایی که این regex در «منبع | عنوان» شان هست • FX_CTX=45 تعداد نویسهٔ دور و بر • الگوی کوتاه ندهید («گری» همهٔ «غربالگری»ها را می‌آورد)
  python3 tools/examfix/refscan.py COURSE show ID [ID …]                  متن کامل سؤال و پاسخ (برای قضاوت)
  python3 tools/examfix/refscan.py COURSE digest [پیشوند منبع]            هر سؤال یک خط: ته صورت سؤال ← گزینهٔ درست
روش کار: اول فهرست تغییرات را بخوان، بعد برای هر تغییر با find همهٔ سؤال‌های آن مبحث را بیاور (از تغییر به سؤال، نه برعکس)."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fxlib as fx


def build(c):
    m, pm, book = fx.load(c); d = fx.wdir(c); of = os.path.join(d, 'ocr.json'); O = json.load(open(of)) if os.path.exists(of) else {}
    T = {}
    for s, n, q in fx.questions(book):
        e = dict(w=f"{s['s']} | {s['t']} | {n}", k=q.get('k'), typed=fx.typed(q), flags=[z for z in ('r', 'note', 'old') if q.get(z)])
        if fx.typed(q):
            e['stem'] = fx.norm(fx.strip_tags(q.get('h', ''))).strip(); e['opts'] = [fx.norm(fx.strip_tags(z)).strip() for z in q.get('o', [])]; e['x'] = fx.norm(fx.strip_tags(q.get('x', ''))).strip()
            hx = [re.sub(r'\s+', ' ', fx.norm(z).replace('\u200e', '').replace('\u200f', '')) for z in O.get(q['i'], {}).get('hx', [])]
            if hx: e['x'] += ' ' + ' '.join(f'[متن عکس: {z}]' for z in hx)
        else:
            qt = fx.norm('\n'.join(O.get(q['i'], {}).get('q', []))).replace('\u200e', '').replace('\u200f', '')
            L = [l.strip() for l in qt.split('\n') if l.strip()]; st, op = [], []
            for l in L:
                parts = re.split(r'(?:^|\s)\W{0,2}(?:الف|ب|ج|د)\s?\)', l)
                if len(parts) > 1 or op:
                    if parts[0].strip() and not op: st.append(parts[0].strip())
                    op += [z.strip() for z in parts[1:] if z.strip()] if len(parts) > 1 else []
                else: st.append(l)
            e['stem'] = ' '.join(st); e['opts'] = op; e['x'] = re.sub(r'\s+', ' ', fx.norm(' '.join(O.get(q['i'], {}).get('a', []))).replace('\u200e', '').replace('\u200f', ''))
        if q.get('note'): e['note'] = fx.strip_tags(q['note'])
        T[q['i']] = e
    json.dump(T, open(os.path.join(d, 'texts.json'), 'w'), ensure_ascii=False)
    print(c, len(T), 'سؤال؛ عکسیِ بدون متن:', sum(1 for e in T.values() if not e['typed'] and not e['stem']))


def ans(e):
    k = e['k']
    return e['opts'][k] if isinstance(k, int) and len(e['opts']) == 4 else ' / '.join(e['opts'])[:90]


def main(a):
    c, cmd = a[0], a[1]
    if cmd == 'build': return build(c)
    T = json.load(open(os.path.join(fx.wdir(c), 'texts.json')))
    if cmd == 'find':
        src = re.compile(os.environ.get('FX_SRC', '')); cx = int(os.environ.get('FX_CTX', '60'))
        T = {i: e for i, e in T.items() if src.search(e['w'])}
        for pat in a[2:]:
            r = re.compile(fx.norm(pat), re.I); print('##', pat)
            for i, e in T.items():
                full = e['stem'] + ' || ' + ' / '.join(e['opts']) + ' >> ' + e['x']
                ms = list(r.finditer(full))
                if ms:
                    m = ms[0]; inq = m.start() < full.index(' >> ')
                    kk = fx.LET[e['k']] if isinstance(e['k'], int) and e['k'] < 4 else e['k']
                    print(f"  {i} [{e['w']}] k={kk} {'Q' if inq else 'A'}×{len(ms)}{' ' + ','.join(e['flags']) if e['flags'] else ''}: …{full[max(0, m.start() - cx):m.end() + cx].replace(chr(10), ' ')}…")
    elif cmd == 'show':
        for i in a[2:]:
            e = T[i]; print(f"== {i} [{e['w']}] کلید: {e['k']} {e['flags']}"); print('سؤال:', e['stem'])
            for j, o in enumerate(e['opts']): print(('✔ ' if j == e['k'] else '  ') + (fx.LET[j] if j < 4 else str(j)) + ') ' + o)
            print('پاسخ:', e['x'][:2500])
            if e.get('note'): print('نکته:', e['note'])
    elif cmd == 'digest':
        pre = a[2] if len(a) > 2 else ''
        for i, e in T.items():
            if e['w'].startswith(pre): print(f"{i} | {e['stem'][-110:]} ← {ans(e)[:60]}")


if __name__ == '__main__': main(sys.argv[1:]) if len(sys.argv) > 2 else print(__doc__)
