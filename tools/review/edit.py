#!/usr/bin/env python3
"""اجرای انتخاب‌های Salla روی صفِ ساخته‌نشدهٔ یک درس. خودش چیزی را در مخزن عوض نمی‌کند؛ آخرش «ramz.py guide ID DIR» و «ramz.py low ID FILE.json» زده می‌شود.
  edit.py pull ID DIR                      صف زندهٔ درس را در DIR می‌گذارد (queue.json، GUIDE.md، hooks.json) و بخش‌ها و شاخه‌هایش را چاپ می‌کند
  edit.py pick REVIEW.json TEXT.txt OUT    متن کپی‌شدهٔ او را می‌خواند: OUT/kept.json (همهٔ ✓ها، برای «ramz.py approve»)، OUT/drop.json (خونه‌هایی که می‌روند) و OUT/pick.json (نکته‌های تازه‌ای که می‌آیند، با متن ویرایش‌شدهٔ خودش: edited)
  edit.py text DIR OUT/edit.json           متن خونه‌هایی که خودش روی صفحه ویرایش کرده؛ قبل از drop
  edit.py drop DIR OUT/drop.json           خونه‌ها را از صف برمی‌دارد، حرف‌ها را از نو می‌چیند و همهٔ ارجاع‌ها را درست می‌کند. متنشان در کلید low می‌ماند
  edit.py place DIR OUT/pick.json PLAN.json  نکته‌های تازه را طبق نقشه به صف اضافه می‌کند. نقشه:
      [{"n":"12", "slots":[…]},                                   خونهٔ تازه ته مبحثِ موجود
       {"title":"…","group":"…","notes":[],"slots":[…]}]          مبحث تازه، شماره را خودش می‌دهد
      هر خونه: {"from":"ن12","q":"تیتر","text":"یک نکته","tag":"شاخه"}. یک «from» می‌تواند چند خونه بشود. همهٔ انتخاب‌ها باید در نقشه باشند، یا با {"skip":{"ن12":"دلیل"}} کنار بروند.
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import ramz
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from terms import fa_terms   # اصطلاح استاندارد انگلیسی فارسی نمی‌شود
fa, en, LET = ramz.fa, ramz.en, ramz.LET
rj = lambda p: json.load(open(p, encoding='utf8'))
def wj(p, o): os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True); json.dump(o, open(p, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
norm = lambda s: re.sub(r'[\s\u200c.،؛:؟]+', '', en(s))
key = lambda s: re.sub(r'\s+', ' ', en(s).replace('\u200c', '').replace('\u200f', '').strip(' .\u200e'))
def pull(i, d):
    with ramz.Tree() as w:
        done = [t for t, s in ramz.state(w, i)[1].items() if s['done'] or s['live']]; G = ramz.unpack(ramz.B(w, i) + '/guide.bin')
    if done: sys.exit('این مبحث‌ها ساخته شده یا در دست‌اند؛ این ابزار فقط برای صفِ دست‌نخورده است: ' + '، '.join(done))
    os.makedirs(d, exist_ok=True)
    for f, x in G.items(): open(f'{d}/{f}', 'w', encoding='utf8').write(x)
    Q = json.loads(G['queue.json'])['topics']; print(len(Q), 'مبحث،', sum(len(t['slots']) for t in Q), 'خونه')
    print('بخش‌ها:', '، '.join(dict.fromkeys(t.get('group', '') for t in Q))); print('شاخه‌ها:', '، '.join(sorted({s['tag'] for t in Q for s in t['slots']})))
def pick(rev, txt, o):
    R = rj(rev); R = R['items'] if isinstance(R, dict) else R; I = {key(r['id']): r for r in R}; V = {k: r['pre'] for k, r in I.items()}
    s = open(txt, encoding='utf8').read()
    # متن بلند را صفحه چند بخش می‌کند (خط نشونهٔ «〔… — بخش k از n〕»)؛ این‌جا نشونه‌ها برداشته و کامل بودن بخش‌ها چک می‌شود
    en = lambda x: int(x.translate(str.maketrans('۰۱۲۳۴۵۶۷۸۹', '0123456789')))
    marks = [(en(a), en(b)) for a, b in re.findall(r'^[ \t]*〔[^〕\n]*بخش\s*(\S+)\s*از\s*(\S+)\s*〕[ \t]*$', s, re.M)]
    if marks:
        n = marks[0][1]; miss = [k for k in range(1, n + 1) if k not in [a for a, _ in marks]]
        if miss or [a for a, _ in marks] != sorted(a for a, _ in marks): sys.exit('بخش‌های متن کامل یا به‌ترتیب نیستند؛ نرسیده: ' + '، '.join(map(str, miss)))
        s = re.sub(r'^[ \t]*〔[^〕\n]*〕[ \t]*\n?', '', s, flags=re.M)
    m = re.search(r'بیاد\s*:(.*?)\n\s*نیاد\s*:(.*?)(?:\n\s*بقیه|\Z)', s, re.S)
    if not m: sys.exit('خط «بیاد:» و «نیاد:» در متن پیدا نشد')
    bad = []
    for part, v in ((m[1], 1), (m[2], 0)):
        for x in re.split('[،,]', part.replace('\n', ' ')):
            k = key(x)
            if k in ('', 'هیچ'): continue
            if k not in I: bad.append(x.strip())
            else: V[k] = v
    if bad: sys.exit('این شناسه‌ها در فهرست نیستند: ' + '، '.join(bad))
    P = [r for k, r in I.items() if r['id'][0] in 'نم' and V[k]]; D = [r['id'] for k, r in I.items() if r['id'][0] not in 'نم' and not V[k]]
    X = {}; e = s.split('ویرایش خودم (', 1)   # متنی که خودش روی صفحه نوشته، جای متن قبلی می‌نشیند
    if len(e) > 1:
        for l in e[1].split('\n')[1:]:
            m2 = re.match(r'\s*-\s*([^:]+):\s*(.*?)\s*⟵\s*(.*\S)\s*$', l)
            if not l.strip(): continue
            if not m2 or key(m2[1]) not in I: sys.exit('این خط ویرایش خوانده نشد: ' + l)
            X[key(m2[1])] = (m2[2], m2[3])
    for r in P:
        if key(r['id']) in X: r['was'] = [r['q'], r['text']]; r['q'], r['text'] = X[key(r['id'])]; r['edited'] = 1
    W = [dict(id=r['id'], q=X[k][0], text=X[k][1], was=[r['q'], r['text']]) for k, r in I.items() if k in X and r['id'][0] not in 'نم' and V[k]]
    wj(o + '/kept.json', [dict(id=r['id'], q=X[k][0] if k in X else r['q'], text=X[k][1] if k in X else r['text']) for k, r in I.items() if V[k]])   # برای ramz.py approve
    wj(o + '/edit.json', W); wj(o + '/pick.json', P); wj(o + '/drop.json', D); print('نکتهٔ تازه‌ای که می‌آید:', len(P), '| خونه‌ای که از صف می‌رود:', len(D), '| تغییر او نسبت به پیشنهاد:', sum(V[k] != r['pre'] for k, r in I.items()), '| ویرایش متن:', sum('edited' in r for r in P), 'تازه و', len(W), 'خونهٔ صف')
def text(d, f):
    Q = rj(d + '/queue.json'); S = {key(s['id']): s for t in Q['topics'] for s in t['slots']}; W = rj(f)
    for w in W:
        s = S.get(key(w['id']))
        if not s: sys.exit('این خونه در صف نیست: ' + w['id'])
        if norm(s['q'] + s['text']) != norm(''.join(w['was'])): sys.exit(f"متن خونهٔ {w['id']} در صف با متن صفحه یکی نیست؛ دستی ببین")
        s['q'], s['text'] = w['q'], w['text']
    wj(d + '/queue.json', Q); print('متن عوض شد:', '، '.join(w['id'] for w in W) or 'هیچ')
def drop(d, f):
    Q = rj(d + '/queue.json'); G = open(d + '/GUIDE.md', encoding='utf8').read(); H = open(d + '/hooks.json', encoding='utf8').read()
    gone = {key(x) for x in rj(f)}; ids = {key(s['id']): s['id'] for t in Q['topics'] for s in t['slots']}; miss = gone - set(ids)
    if miss: sys.exit('این خونه‌ها در صف نیستند (صف عوض شده؟): ' + '، '.join(sorted(miss)))
    mp = {}; T = Q['topics']; empty = []
    for t in T:
        mv = [s for s in t['slots'] if key(s['id']) in gone]; t['slots'] = [s for s in t['slots'] if s not in mv]
        if mv: t['low'] = t.get('low', []) + [dict(q=s['q'], text=s['text']) for s in mv]
        for k, s in enumerate(t['slots']): mp[s['id']] = f"{fa(t['n'])} {LET[k]}"
        if not t['slots']: empty.append(t)
    for t in empty:   # مبحثِ خالی برداشته می‌شود و متنش به نزدیک‌ترین مبحثِ همان بخش می‌رود
        i = T.index(t); c = [x for x in T if x not in empty and x.get('group') == t.get('group')] or [x for x in T if x not in empty]
        h = min(c, key=lambda x: abs(T.index(x) - i)); h['low'] = h.get('low', []) + [dict(x, text=x['text'] + f" ({t['title']})") for x in t['low']]
        print(f"مبحث {t['n']} «{t['title']}» خالی شد؛ متنش ته مبحث {h['n']} «{h['title']}» رفت")
    Q['topics'] = T = [t for t in T if t not in empty]; B = '(?<![۰-۹])(%s)(?![\u0621-\u06cc\u200c])'
    dead = re.compile(B % ('|'.join(sorted((re.escape(ids[g]) for g in gone), key=len, reverse=True)) or '$^')); pat = re.compile(B % '|'.join(sorted(map(re.escape, mp), key=len, reverse=True)))
    for t in T:
        for x in t.get('notes') or []:
            if dead.search(x): print('⚠ یادداشت به خونهٔ رفته اشاره دارد، دستی درستش کن: مبحث', t['n'], '|', x)
        cut = [b for b in t.get('needs', []) if key(b) in gone]
        if cut: print('⚠ پایهٔ رفته از needs برداشته شد: مبحث', t['n'], cut); t['needs'] = [b for b in t['needs'] if b not in cut]
    for n, x in (('GUIDE.md', G), ('hooks.json', H)):
        for l in x.split('\n'):
            if dead.search(l): print('⚠', n, 'به خونهٔ رفته اشاره دارد:', l[:200])
    r = lambda x: pat.sub(lambda m: mp[m[1]], x)
    for t in T:
        t['notes'] = [r(x) for x in t.get('notes') or []]; t['needs'] = [mp[b] for b in t.get('needs', [])]
        for s in t['slots']: s['id'] = mp[s['id']]
    wj(d + '/queue.json', Q); open(d + '/GUIDE.md', 'w', encoding='utf8').write(r(G)); open(d + '/hooks.json', 'w', encoding='utf8').write(r(H))
    print('ماند:', len(T), 'مبحث،', sum(len(t['slots']) for t in T), 'خونه')
def place(d, pk, plan):
    Q = rj(d + '/queue.json'); T = {t['n']: t for t in Q['topics']}; P = {key(r['id']): r['id'] for r in rj(pk)}; N = rj(plan)
    tags = {s['tag'] for t in Q['topics'] for s in t['slots']}; old = {norm(s['q'] + s['text']): s['id'] for t in Q['topics'] for s in t['slots']}; used = set(); E = []; new = []
    for q in N:
        if 'skip' in q: used |= {key(k) for k in q['skip']}; continue
        if 'n' in q:
            t = T.get(str(en(q['n'])))
            if not t: E.append(f"مبحث {q['n']} در صف نیست"); continue
            t['notes'] = (t.get('notes') or []) + q.get('notes', [])
        else:
            n = str(max(int(x) for x in T) + 1); t = dict(n=n, title=q['title'], group=q['group'], notes=q.get('notes', []), slots=[], needs=q.get('needs', [])); T[n] = t; Q['topics'].append(t); new.append(n)
        for s in q['slots']:
            f = [key(x) for x in (s['from'] if isinstance(s['from'], list) else [s['from']])]; used |= set(f); k = norm(s['q'] + s['text'])
            if set(f) - set(P): E.append(f"او این را انتخاب نکرده: {s['from']}")
            if s['tag'] not in tags: E.append(f"شاخهٔ ناشناخته: {s['tag']} ({s['q']})")
            E += [f"معادل فارسی: {m} ({s['from']})" for m in fa_terms(s['q'] + ' ' + s['text'])]
            if k in old: E.append(f"تکراری با {old[k]}: {s['q']}")
            if len(t['slots']) >= len(LET): E.append(f"مبحث {t['n']} جا ندارد"); continue
            old[k] = f"{fa(t['n'])} {LET[len(t['slots'])]}"; t['slots'].append(dict(id=old[k], q=s['q'], text=s['text'], tag=s['tag'], maybe=bool(s.get('maybe')), src=s['from']))
    left = set(P) - used
    if left: E.append('این انتخاب‌ها در نقشه نیستند: ' + '، '.join(P[k] for k in sorted(left)))
    if used - set(P): E.append('شناسهٔ ناشناخته در نقشه: ' + '، '.join(sorted(used - set(P))))
    if E: sys.exit('\n'.join(dict.fromkeys(E)))
    wj(d + '/queue.json', Q); print('مبحث تازه:', '، '.join(new) or 'هیچ', '| کل:', len(Q['topics']), 'مبحث،', sum(len(t['slots']) for t in Q['topics']), 'خونه')
    big = [f"{t['n']} ({len(t['slots'])})" for t in Q['topics'] if len(t['slots']) > 12]
    if big: print('بیشتر از ۱۲ خونه، بهتر است بشکنند:', '، '.join(big))
if __name__ == '__main__':
    c = dict(pull=pull, pick=pick, text=text, drop=drop, place=place)
    if len(sys.argv) < 2 or sys.argv[1] not in c: sys.exit(__doc__)
    c[sys.argv[1]](*sys.argv[2:])
