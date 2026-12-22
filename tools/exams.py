#!/usr/bin/env python3
"""کتاب‌های «آزمون‌های <درس>» توی کتابخونه.
  PIN='رمز شخصی' PUB='رمز عمومی' python3 tools/exams.py list
  PIN=… PUB=… python3 tools/exams.py open COURSE out.html      (نسخهٔ کامل خود سلا)
  PIN=… PUB=… python3 tools/exams.py add COURSE sets.json      (سِت جدید؛ هم برای سلا، هم رمز عمومی، هم exams/)
  PIN=… PUB=… python3 tools/exams.py rebuild [COURSE …]        (بعد از عوض شدن قالب exambook.html)
sets.json = [{"id":شناسهٔ یکتا,"s":منبع,"t":عنوان,"q":[سؤال‌ها طبق exambook.py]}] ؛ سِتی که id تکراری داشته باشه جای قبلی می‌شینه.
هر درس فقط یک فایل داره (timex-COURSE). چیزهایی که فقط مال سلاست (pw یعنی غلط‌های قبلی، و mig) توی patch کتاب مخفیِ exam-COURSE می‌مونه و توی فایل عمومی نمی‌ره.
add --pub و publish از قبل مونده‌ان: add همیشه عمومی هم هست و publish دیگه کاری نمی‌کنه.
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


def full(c):
    """کتاب کاملِ یه درس: فایل عمومی + چیزهای شخصیِ سلا. (مشخصات مخفی، مشخصات عمومی، کتاب)"""
    m = hid()['exam-' + c]; pm = pub()[m['rep']]; b = read(pm, PUB); p = dict(m['patch']); pw = p.pop('pw', {})
    b['pubmig'] = b.get('mig', []); b.update(p)
    for s in b['sets']:
        for q in s['q']:
            if q['i'] in pw: q['pw'] = pw[q['i']]
    return m, pm, b


def put(book, m, pm):
    book = dict(book); pmig = book.pop('pubmig', []); patch = {'id': m['id']}
    if book.get('mig', []) != pmig: patch['mig'] = book['mig']
    pw = {q['i']: q['pw'] for s in book['sets'] for q in s['q'] if 'pw' in q}
    if pw: patch['pw'] = pw
    pb = dict(book, id=pm['id'], mig=pmig, sets=[dict(s, q=[{k: v for k, v in q.items() if k != 'pw'} for q in s['q']]) for s in book['sets']])
    f = tempfile.mktemp('.html'); n = exambook.build(pb, f)
    keep = ('id', 'color', 'icon', 'path'); same = dict(title=book['title'], sub=fa(n) + ' سؤال', shelf='آزمون‌ها')
    lock('add', PUB, f, json.dumps({**{k: pm[k] for k in keep}, **same}, ensure_ascii=False)); os.remove(f)
    lock('link-hidden', PIN, json.dumps({**{k: m[k] for k in keep}, **same, 'rep': pm['id'], 'patch': patch}, ensure_ascii=False)); print(m['id'], n)


def merge(book, sets):
    ids = {s['id'] for s in sets}; book['sets'] = [s for s in book['sets'] if s['id'] not in ids] + sets
    order = []; [order.append(s['s']) for s in book['sets'] if s['s'] not in order]
    order.sort(key=lambda s: not s.startswith('تایمکس')); book['sets'].sort(key=lambda s: order.index(s['s']))


def main(a):
    if a[0] == 'list':
        for b in hid().values():
            if b['id'].startswith('exam-'): print(b['id'][5:], b['title'], b['sub'], 'عمومی: ' + b['rep'] if b.get('rep') else '')
    elif a[0] == 'open': b = full(a[1])[2]; b.pop('pubmig'); exambook.build(b, a[2]); print([(s['id'], s['s'], s['t'], len(s['q'])) for s in b['sets']])
    elif a[0] == 'add':
        c, sets = a[1], json.load(open(a[2], encoding='utf-8'))
        if 'exam-' + c in hid(): m, pm, book = full(c)
        else:
            nm, col, ic = NEW[c]; m = dict(id='exam-' + c, color=col, icon=ic, path=f'exam-{c}.html'); pm = dict(m, id='timex-' + c, path=f'timex-{c}.html')
            book = dict(id=m['id'], title='آزمون‌های ' + nm, key='exam_' + c, color=col, sets=[])
        merge(book, sets); put(book, m, pm)
    elif a[0] == 'publish': print('لازم نیست؛ add خودش همه‌جا منتشر می‌کنه')
    elif a[0] == 'rebuild':
        for i in [b[5:] for b in hid() if b.startswith('exam-')]:
            if len(a) == 1 or i in a[1:]: m, pm, book = full(i); put(book, m, pm)


if __name__ == '__main__': main(sys.argv[1:]) if len(sys.argv) > 1 else print(__doc__)
