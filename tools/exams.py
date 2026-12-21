#!/usr/bin/env python3
"""کتاب‌های «آزمون‌های <درس>» توی کتابخونه.
  PIN='رمز شخصی' PUB='رمز عمومی' python3 tools/exams.py list
  PIN=… PUB=… python3 tools/exams.py open COURSE out.html           (نسخهٔ کامل خود سلا)
  PIN=… PUB=… python3 tools/exams.py add COURSE sets.json [--pub]   (سِت جدید؛ --pub یعنی مهران هم ببینه، مثل تایمکس)
  PIN=… PUB=… python3 tools/exams.py publish [COURSE …]             (کتاب کامل رو برای رمز عمومی هم می‌ذاره؛ بعد از هر add بزن. pw یعنی غلط‌های قبلی سلا توی نسخهٔ عمومی نمی‌ره)
  PIN=… PUB=… python3 tools/exams.py rebuild [COURSE …]             (بعد از عوض شدن قالب exambook.html)
sets.json = [{"id":شناسهٔ یکتا,"s":منبع,"t":عنوان,"q":[سؤال‌ها طبق exambook.py]}] ؛ سِتی که id تکراری داشته باشه جای قبلی می‌شینه.
هر درس یک کتاب مخفی کامل داره (exam-COURSE) و اگه منبع عمومی داشته باشه یک کتاب عمومی هم داره؛ rep توی کتاب مخفی، نسخهٔ عمومی رو از دید سلا برمی‌داره.
"""
import json, os, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(H); sys.path.insert(0, H)
import exambook
PIN, PUB = os.environ.get('PIN', ''), os.environ.get('PUB', '')
NEW = {'neuro': ('نورولوژی', '#51508f', 'brain'), 'uro': ('ارولوژی', '#a0522d', 'kidney'), 'derm': ('پوست', '#b06a52', 'drop'), 'ent': ('گوش و حلق و بینی', '#3c7a72', 'headphones'),
       'psych': ('روان‌پزشکی', '#7b5ea7', 'brain'), 'radio': ('رادیولوژی', '#4a5a6a', 'bone'), 'pharma': ('فارماکولوژی', '#4b7f3a', 'pill'), 'epi': ('آمار و اپیدمیولوژی', '#5d6b2f', 'book'), 'ethics': ('اخلاق پزشکی', '#7a6a4f', 'book')}
fa = lambda n: str(n).translate(str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹'))


def lock(*a):
    r = subprocess.run([sys.executable, os.path.join(H, 'lock.py'), *a], capture_output=True, text=True)
    if r.returncode: raise SystemExit((r.stderr or r.stdout).strip().splitlines()[-1])
    return r.stdout


hid = lambda: {b['id']: b for b in json.loads(lock('list-hidden', PIN))}
pub = lambda: {b['id']: b for b in json.load(open(os.path.join(ROOT, 'books.json'), encoding='utf-8'))['books']}


def read(b, pin):
    f = tempfile.mktemp('.html'); lock('decrypt', pin, os.path.join(ROOT, 'books', b['file']), f); r = exambook.load(f); os.remove(f); return r


def put(book, meta, private):
    f = tempfile.mktemp('.html'); n = exambook.build(book, f)
    meta = {k: v for k, v in meta.items() if k not in ('v', 'enc')}; meta.update(title=book['title'], sub=fa(n) + ' سؤال', shelf='آزمون‌ها')
    lock('add-hidden' if private else 'add', PIN if private else PUB, f, json.dumps(meta, ensure_ascii=False)); os.remove(f); print(meta['id'], n)


def merge(book, sets):
    ids = {s['id'] for s in sets}; book['sets'] = [s for s in book['sets'] if s['id'] not in ids] + sets
    order = []; [order.append(s['s']) for s in book['sets'] if s['s'] not in order]
    order.sort(key=lambda s: not s.startswith('تایمکس')); book['sets'].sort(key=lambda s: order.index(s['s']))


def main(a):
    if a[0] == 'list':
        for b in hid().values():
            if b['id'].startswith('exam-'): print(b['id'][5:], b['title'], b['sub'], 'عمومی: ' + b['rep'] if b.get('rep') else '')
    elif a[0] == 'open': b = read(hid()['exam-' + a[1]], PIN); exambook.build(b, a[2]); print([(s['id'], s['s'], s['t'], len(s['q'])) for s in b['sets']])
    elif a[0] == 'add':
        c, sets, h, p = a[1], json.load(open(a[2], encoding='utf-8')), hid(), pub(); m = h.get('exam-' + c)
        if m: book = read(m, PIN)
        else:
            nm, col, ic = NEW[c]; m = dict(id='exam-' + c, title='', color=col, icon=ic, path=f'exam-{c}.html'); book = dict(id=m['id'], title='آزمون‌های ' + nm, key='exam_' + c, color=col, sets=[])
        merge(book, sets)
        if '--pub' in a:
            pid = m.get('rep') or 'timex-' + c; m['rep'] = pid; pm = p.get(pid) or dict(id=pid, color=m['color'], icon=m['icon'], path=pid + '.html')
            pb = read(p[pid], PUB) if pid in p else dict(book, id=pid, sets=[], docs=[]); merge(pb, sets); put(pb, pm, False)
        put(book, m, True)
    elif a[0] == 'publish':
        for i in [b for b in hid() if b.startswith('exam-') and (len(a) == 1 or b[5:] in a[1:])]:
            m, p = hid()[i], pub(); book = read(m, PIN); pid = m.get('rep') or 'timex-' + i[5:]; pm = p.get(pid) or dict(id=pid, color=m['color'], icon=m['icon'], path=pid + '.html')
            old = read(p[pid], PUB) if pid in p else dict(key=book['key'], mig=[])
            pb = dict(book, id=pid, key=old['key'], mig=old.get('mig', []), sets=[dict(s, q=[{k: v for k, v in q.items() if k != 'pw'} for q in s['q']]) for s in book['sets']])
            put(pb, pm, False)
            if m.get('rep') != pid: m['rep'] = pid; put(book, m, True)
    elif a[0] == 'rebuild':
        h, p = hid(), pub()
        for b in list(h.values()):
            if b['id'].startswith('exam-') and (len(a) == 1 or b['id'][5:] in a[1:]):
                put(read(b, PIN), b, True)
                if b.get('rep'): put(read(p[b['rep']], PUB), p[b['rep']], False)


if __name__ == '__main__': main(sys.argv[1:]) if len(sys.argv) > 1 else print(__doc__)
