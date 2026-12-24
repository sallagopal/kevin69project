#!/usr/bin/env python3
"""کار هم‌زمان چند چت روی «جمع‌بندی» یک کتاب. هر فصل فایل جدای خودش را دارد؛ هیچ چتی فایل چت دیگر را عوض نمی‌کند.
رمز شخصی از متغیر محیطی REF_PIN خوانده می‌شود و هیچ‌جا نوشته نمی‌شود.
  status  ID                 فصل‌های آماده، در دست کار و آزاد
  start   ID 22 [6 ...]      فصل را رزرو می‌کند و پوشهٔ کار را در /home/claude/sum/ID می‌سازد
  start   ID next            گروه آزاد بعدی را خودش برمی‌دارد (برای چند چت با یک پیام یکسان)
  shot    ID 22 [-l]         ساخت محلی و عکس صفحه برای دیدن (‎-l حالت روز)
  publish ID 22              کنترل، ساخت روی تازه‌ترین نسخهٔ مخزن، انتشار؛ اگر چت دیگری زودتر منتشر کرد خودش از نو می‌سازد
  release ID 22              پس دادن فصل رزروشده
  new     ID DIR             کتاب تازه؛ DIR: book.json، chapters.json، text.md، keys.md، GUIDE.md (قالب از obgyn1-sum کپی می‌شود)
  guide   ID DIR             عوض کردن دستور کار، متن یا قالب مشترک کتاب (قالب قفل است؛ فقط با تأیید Salla)
  chain   add ID [ID ...]    کتاب را به زنجیرهٔ خودکار اضافه می‌کند (کارهای زمان‌بندی‌شدهٔ «زنجیرهٔ جمع‌بندی» از روی همین فهرست کار می‌کنند)
  chain   rm ID | all        کتاب را از زنجیره و صف برمی‌دارد
  chain   queue ID [ID ...]  کتاب را در صف می‌گذارد؛ هر وقت کتابی کامل شد، کتاب بعدیِ صف خودش وارد زنجیره می‌شود
  chain   keep N             چند کتاب هم‌زمان در زنجیره بماند (جای خالی از صف پر می‌شود)
  chain   list               وضعیت کتاب‌های زنجیره (پین نمی‌خواهد)
  chain   next               کتابی که نوبت بعدی باید رویش کار کند، یا این‌که جای خالی نیست (پین نمی‌خواهد)
"""
import glob, io, json, os, random, re, secrets, shutil, subprocess, sys, tempfile, time, zipfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = '/home/claude/sum'
ENGINE = ['app.js', 'build.py', 'dsl.py', 'figs.py', 'shot.py', 'style.css']
STALE = 12 * 3600
NUMBERED = 'refs/numbered.json'  # فصل‌هایی که پیش از ۲۰۲۶-۱۲-۲۲ منتشر شدند و شمارهٔ سؤال در صفحه‌شان می‌ماند؛ در هر فصل دیگر شماره‌ها فقط برای کنترل در src هستند و به صفحه نمی‌رسند
NOTE = 'Salla شمارهٔ سؤال را در صفحهٔ جمع‌بندی نمی‌خواهد. (س ۴ و ۵)، ستون سوم تیتر و شمارهٔ آخر خط Q را مثل قبل در src بنویس؛ فقط برای کنترل پوشش‌اند و ابزار خودش از صفحه حذفشان می‌کند. پس جمله بدون آن‌ها هم باید کامل باشد، و داخل جمله هیچ‌وقت «در سؤال ۲۴» یا «کلید س ۲۴» ننویس (بنویس «در یک سؤال» یا «کلید کتاب»).'
CHAIN = 'refs/chain.json'  # فهرست کتاب‌های زنجیرهٔ خودکار + شمارهٔ فصل‌های هر گروه (تا بدون پین بشود نوبت داد)
CSTALE = 3 * 3600          # در زنجیره، رزروِ کهنه‌تر از این مرده حساب می‌شود و فصلش دوباره آزاد است
LIVE = 75 * 60             # رزروِ تازه‌تر از این یعنی یک چت الان روی آن کتاب کار می‌کند
CAP, CAPALL = 3, 15        # سقف چت هم‌زمان برای هر کتاب و برای کل زنجیره
en = lambda s: s.translate(str.maketrans('۰۱۲۳۴۵۶۷۸۹', '0123456789'))
fa = lambda s: str(s).translate(str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹'))
def git(*c, cwd=ROOT, check=True):
    r = subprocess.run(['git', *c], cwd=cwd, capture_output=True, text=True)
    if check and r.returncode: raise RuntimeError(' '.join(c[:3]) + ': ' + r.stderr[-600:])
    return r
def ref(w, *a): subprocess.run([sys.executable, os.path.join(w, 'tools/ref.py'), *a], check=True, env=os.environ)
class Tree:
    """نسخهٔ موقت و سبک از تازه‌ترین main (بدون پوشهٔ کتاب‌ها)"""
    def __enter__(s):
        for i in range(6):
            r = git('fetch', '-q', '--depth=1', 'origin', 'main', check=False)
            if not r.returncode: break
            time.sleep(3 + random.random() * 5)
        else: raise RuntimeError(r.stderr)
        s.w = tempfile.mkdtemp(); os.rmdir(s.w); sha = git('rev-parse', 'FETCH_HEAD').stdout.strip()
        git('worktree', 'add', '-q', '--no-checkout', '--detach', s.w, sha)
        git('sparse-checkout', 'set', '--no-cone', '/tools/*.py', '/tools/sumshell/', '/refs/', '/books.json', cwd=s.w); git('checkout', '-q', cwd=s.w)
        return s.w
    def __exit__(s, *a): git('worktree', 'remove', '--force', s.w, check=False); shutil.rmtree(s.w, ignore_errors=True)
def push(w, msg):
    git('add', '-A', '--sparse', '.', cwd=w); 
    if not git('status', '--porcelain', cwd=w).stdout.strip(): return True
    git('commit', '-q', '-m', msg, cwd=w)
    r = git('-c', 'push.negotiate=true', 'push', '-q', 'origin', 'HEAD:main', cwd=w, check=False)
    if r.returncode and not re.search('reject|fetch first|non-fast|failed to push|429|lock', r.stderr): raise RuntimeError(r.stderr[-600:])
    return not r.returncode
def retry(fn):
    for i in range(12):
        with Tree() as w:
            m = fn(w)
            if m is None or push(w, m): return
        print('چت دیگری هم‌زمان منتشر کرد؛ از نسخهٔ تازه دوباره می‌سازم'); time.sleep(2 + random.random() * 6 * (i + 1))
    sys.exit('بعد از ۱۲ بار نشد؛ بعداً همین دستور را دوباره بزن')
ALIAS = {'ped1-sum': 'ped-sum', 'ped2-sum': 'ped-sum', 'ped3-sum': 'ped-sum'}  # سه جلد اطفال یکی شده‌اند
D = lambda w, i: os.path.join(w, 'refs', i)
def done(w, i): return {int(os.path.basename(f)[:2]) for f in glob.glob(D(w, i) + '/ch/*.bin')}
def claims(w, i, stale=STALE):
    r = {}
    for f in glob.glob(D(w, i) + '/ch/*.claim'):
        t, k = open(f).read().split()
        if time.time() - int(t) < stale: r[int(os.path.basename(f)[:2])] = k
    return r
def chain_get(w):
    p = os.path.join(w, CHAIN); return json.load(open(p, encoding='utf8')) if os.path.exists(p) else {'books': []}
def chain_put(w, c): json.dump(c, open(os.path.join(w, CHAIN), 'w', encoding='utf8'), ensure_ascii=False)
def chain_state(w, b):
    i = b['id']; dn = done(w, i); busy = dn | set(claims(w, i, CSTALE)); live = set()
    for f in glob.glob(D(w, i) + '/ch/*.claim'):
        t, k = open(f).read().split()
        if time.time() - int(t) < LIVE: live.add(k)
    allc = {n for g in b['plan'] for n in g}
    return dict(id=i, total=len(allc), done=len(allc & dn), free=len([1 for g in b['plan'] if [n for n in g if n not in busy]]), live=len(live))
def chain_entry(w, i):
    if not os.path.exists(D(w, i) + '/guide.bin'): sys.exit(f'کتاب {i} پیدا نشد؛ شناسه‌ها در refs/README.md هستند')
    t = tempfile.mkdtemp(); ref(w, 'open', D(w, i) + '/guide.bin', t)
    P = json.load(open(t + '/book.json')).get('plan') or [[m['n']] for m in json.load(open(t + '/chapters.json'))]
    shutil.rmtree(t); return {'id': i, 'plan': P}
def chain(a):
    sub, ids = a[0], [ALIAS.get(x, x) for x in a[1:]]
    if sub in ('add', 'queue') and ids:
        def f(w):
            c = chain_get(w); q = c.setdefault('queue', []); act = {b['id'] for b in c['books']}
            for i in ids:
                if i in act: continue
                old = [b for b in q if b['id'] == i]
                if sub == 'queue' and old: continue
                b = old[0] if old else chain_entry(w, i)
                if sub == 'add': c['queue'] = q = [x for x in q if x['id'] != i]; c['books'].append(b); act.add(i)
                else: q.append(b)
            chain_put(w, c); return ('زنجیره: + ' if sub == 'add' else 'صف زنجیره: + ') + '، '.join(ids)
        retry(f); print('به زنجیره اضافه شد:' if sub == 'add' else 'در صف زنجیره رفت:', *ids)
    elif sub == 'rm' and ids:
        def f(w):
            c = chain_get(w); k = lambda b: ids != ['all'] and b['id'] not in ids; n = len(c['books']) + len(c.get('queue', []))
            c['books'] = [b for b in c['books'] if k(b)]; c['queue'] = [b for b in c.get('queue', []) if k(b)]
            if len(c['books']) + len(c['queue']) == n: return None
            chain_put(w, c); return 'زنجیره: − ' + '، '.join(ids)
        retry(f); print('از زنجیره و صف برداشته شد:', *ids)
    elif sub == 'keep' and ids:
        def f(w): c = chain_get(w); c['keep'] = int(en(ids[0])); chain_put(w, c); return f'زنجیره: {ids[0]} کتاب هم‌زمان'
        retry(f); print('ذخیره شد')
    elif sub in ('list', 'next'):
        S = []; Q = []
        def f(w):
            c = chain_get(w); S[:] = [chain_state(w, b) for b in c['books']]; fin = {s['id'] for s in S if s['done'] >= s['total']}; msg = []
            if fin: c['books'] = [b for b in c['books'] if b['id'] not in fin]; msg.append('کامل شد ' + '، '.join(sorted(fin)))
            q = list(c.get('queue', [])); n0 = len(q)
            while q and len(c['books']) < c.get('keep', 0):  # جای کتابِ تمام‌شده را کتاب بعدیِ صف می‌گیرد
                b = q.pop(0)
                if not os.path.exists(D(w, b['id']) + '/guide.bin'): continue
                s = chain_state(w, b)
                if s['done'] < s['total']: c['books'].append(b); S.append(s); msg.append('نوبتِ ' + b['id'])
            Q[:] = [b['id'] for b in q]
            if not fin and len(q) == n0: return None
            c['queue'] = q; chain_put(w, c); return 'زنجیره: ' + '؛ '.join(msg or ['صف مرتب شد'])
        retry(f)
        for s in S: print(f"{s['id']}: {s['done']} فصل از {s['total']} آماده" + ('، کامل شد و از زنجیره برداشته شد' if s['done'] >= s['total'] else f"، {s['free']} گروه آزاد، {s['live']} چت در حال کار"))
        S = [s for s in S if s['done'] < s['total']]
        if Q: print('در صف:', *Q)
        if sub == 'list': return print('' if S else 'زنجیره خالی است')
        cand = [s for s in S if s['free'] and s['live'] < CAP]
        if not S: print('زنجیره خالی است')
        elif not cand or sum(s['live'] for s in S) >= CAPALL: print('الان جای خالی نیست')
        else: print('کتاب بعدی:', min(cand, key=lambda s: (s['live'], random.random()))['id'])  # بین کتاب‌های هم‌وضع، شانسی
    else: sys.exit(__doc__)
def load(w, i, to):
    """قالب مشترک و همهٔ فصل‌های منتشرشده را باز می‌کند"""
    os.makedirs(to, exist_ok=True); ref(w, 'open', D(w, i) + '/guide.bin', to)
    for d in ('src', 'ch', 'figs.d'): os.makedirs(f'{to}/{d}', exist_ok=True)
    for f in sorted(glob.glob(D(w, i) + '/ch/*.bin')):
        t = tempfile.mkdtemp(); ref(w, 'open', f, t); place(t, to); shutil.rmtree(t)
def place(a, to):
    for f in os.listdir(a): shutil.copy(f'{a}/{f}', f"{to}/{ {'.txt':'src','.html':'ch','.py':'figs.d'}[os.path.splitext(f)[1]] }/{f}")
def mine(d, n): return [f for f in (f'{d}/src/{n:02d}.txt', f'{d}/ch/{n:02d}.html', f'{d}/figs.d/{n:02d}.py') if os.path.exists(f) and not (f.endswith('html') and os.path.exists(f'{d}/src/{n:02d}.txt'))]
def section(text, n, last):
    h = lambda k: re.search(rf'(?m)^# فصل {fa(k)} —', text)
    a, b = h(n), h(n + 1)
    if a:
        b = b or re.compile(r'(?m)^# فصل [۰-۹]+ —').search(text, a.end())  # شماره‌ها ممکن است پشت‌سرهم نباشند (مثل بخش‌های یک فصل بزرگ)
        return text[a.start():b.start() if b else len(text)]
    q = lambda k: text.find(f'【فصل {fa(k)} ،')
    a, b = q(n), q(n + 1)
    if a < 0: sys.exit(f'فصل {n} در text.md پیدا نشد')
    return text[max(0, a - 3000):b if b > 0 else len(text)]
def used(t):
    r = set()
    for x in re.split('،| و ', en(t)):
        m = re.findall(r'\d+', x)
        if 'تا' in x and len(m) == 2: r |= set(range(int(m[0]), int(m[1]) + 1))
        else: r |= set(map(int, m))
    return r
def numbered(w, i):
    p = os.path.join(w, NUMBERED); return set(json.load(open(p)).get(i, [])) if os.path.exists(p) else set()
def bare(t):
    """شمارهٔ سؤال‌ها را از نوشتهٔ یک فصل برمی‌دارد"""
    o = []
    for l in t.split('\n'):
        l = re.sub(r'[ \u200c]*\(س [^)]*\)', '', l)
        if l.startswith('# ') and l.count('|') > 1: l = '|'.join(l.split('|')[:2])
        elif l.startswith('Q ') and l.count(' = ') == 2: l = l.rsplit(' = ', 1)[0] + ' = \u2063'  # نشانهٔ نامرئی؛ build برمی‌دارد
        o.append(l)
    return '\n'.join(o)
def clean(d, n):
    b = [f'  خط {k}: {l[:90]}' for k, l in enumerate(bare(open(f'{d}/src/{n:02d}.txt', encoding='utf8').read()).split('\n'), 1) if re.search(r'(?<![آ-ی\u200c])(سؤال|سوال|س)(‌?های)? ?[۰-۹0-9]+', l)] if os.path.exists(f'{d}/src/{n:02d}.txt') else []
    if b: sys.exit(f'شمارهٔ سؤال داخل جمله‌های فصل {n} مانده؛ جمله را بدون شماره بنویس:\n' + '\n'.join(b))
def cover(d, n):
    m = next(m for m in json.load(open(d + '/chapters.json')) if m['n'] == n); q, s0 = m['q'], m.get('s', 1); f = f'{d}/src/{n:02d}.txt'  # s: شمارهٔ اولین سؤال، وقتی یک فصل کتاب چند بخش شده
    if not os.path.exists(f): return
    t = open(f, encoding='utf8').read(); head = set(); body = set()
    for l in t.split('\n'):
        if l.startswith('# ') and l.count('|') > 1: head |= used(l.split('|')[2])
        elif l.startswith('Q ') and ' = ' in l: body |= used(l.rsplit(' = ', 1)[1])
        for x in re.findall(r'\(س ([^)]*)\)', l): body |= used(x)
    miss = [x for x in range(s0, s0 + q) if x not in head | body]
    only = [x for x in range(s0, s0 + q) if x in head and x not in body]
    if only: print('این سؤال‌ها فقط در تیتر آمده‌اند؛ دوباره ببین نکته‌شان واقعاً نوشته شده:', *only)
    if miss: sys.exit('این سؤال‌ها هیچ‌جای جمع‌بندی نیامده‌اند: ' + ' '.join(map(str, miss)))
    print(f'هر {q} سؤال فصل {n} شماره خورده است')
def build(d, keep):
    """keep: فصل‌های قدیمی که شماره در صفحه‌شان می‌ماند؛ src بقیه فقط هنگام ساخت بی‌شماره می‌شود"""
    raw = {f: open(f, encoding='utf8').read() for f in glob.glob(d + '/src/*.txt') if int(os.path.basename(f)[:2]) not in keep}
    try:
        for f, t in raw.items(): open(f, 'w', encoding='utf8').write(bare(t))
        r = subprocess.run([sys.executable, d + '/build.py'], capture_output=True, text=True); print(r.stdout[-1500:], end='')
    finally:
        for f, t in raw.items(): open(f, 'w', encoding='utf8').write(t)
    if r.returncode: raise SystemExit(r.stderr[-1200:])
    o = d + '/out.html'; h = open(o, encoding='utf8').read(); open(o, 'w', encoding='utf8').write(h.replace(' <small>س \u2063</small>', ''))
def label(i, xs):
    """«۱۵-۳» یا «15-3» را به شمارهٔ داخلی همان بخش تبدیل می‌کند"""
    if not any(re.fullmatch(r'\d+-\d+', en(x)) for x in xs): return xs
    with Tree() as w: t = tempfile.mkdtemp(); ref(w, 'open', D(w, i) + '/guide.bin', t)
    L = {'-'.join(re.findall(r'\d+', en(m['l']))): str(m['n']) for m in json.load(open(t + '/chapters.json')) if m.get('l')}
    return [L.get(en(x), x) for x in xs]
def main(a):
    if a and a[0] == 'chain': return chain(a[1:] or ['list'])
    if len(a) < 2: sys.exit(__doc__)
    cmd, i, rest = a[0], a[1], a[2:]
    if i in ALIAS:
        if i == 'ped1-sum': rest = [f'10-{int(en(x)) - 50}' if re.fullmatch('5[1-7]', en(x)) else x for x in rest]  # شمارهٔ قدیمی بخش‌های نوزادان
        print(f'{i} حالا بخشی از {ALIAS[i]} است'); i = ALIAS[i]
    loc = f'{WORK}/{i}'
    if cmd in ('start', 'shot', 'publish', 'release'): rest = label(i, rest)
    if cmd == 'status':
        with Tree() as w:
            t = tempfile.mkdtemp(); ref(w, 'open', D(w, i) + '/guide.bin', t); C = json.load(open(t + '/chapters.json')); dn, cl = done(w, i), claims(w, i)
        for m in C: print(f"{m['n']:>3} {'آماده' if m['n'] in dn else 'در دست کار' if m['n'] in cl else 'آزاد'}  {m['l'] + ' ' if m.get('l') else ''}{m['t']} ({m['q']} سؤال)")
    elif cmd == 'start':
        tok = secrets.token_hex(6); got = []
        def f(w):
            t = tempfile.mkdtemp(); ref(w, 'open', D(w, i) + '/guide.bin', t); C = {m['n'] for m in json.load(open(t + '/chapters.json'))}; P = json.load(open(t + '/book.json')).get('plan', []); nx = bool(rest) and rest[0] == 'next'; busy = done(w, i) | set(claims(w, i, CSTALE if nx and i in {b['id'] for b in chain_get(w)['books']} else STALE))
            if nx:
                g = [[n for n in x if n not in busy] for x in P]; g = [x for x in g if x]
                if not g: sys.exit('فصل آزادی نمانده؛ status را ببین')
                got[:] = g[0]
            else:
                got[:] = [int(en(x)) for x in rest]; cl = claims(w, i)
                for n in got:
                    if n not in C: sys.exit(f'فصل {n} وجود ندارد')
                    if n in cl: sys.exit(f'فصل {n} الان در چت دیگری در دست کار است')
            if not got: sys.exit(__doc__)
            os.makedirs(D(w, i) + '/ch', exist_ok=True)
            for n in got: open(D(w, i) + f'/ch/{n:02d}.claim', 'w').write(f'{int(time.time())} {tok}')
            return f'{i}: رزرو فصل ' + '، '.join(map(fa, got))
        retry(f)
        if os.path.exists(loc): os.rename(loc, f'{loc}.old-{int(time.time())}')  # نوشتهٔ قبلی همین چت گم نشود
        with Tree() as w: load(w, i, loc)
        open(loc + '/.token', 'w').write(tok); os.makedirs(loc + '/read', exist_ok=True)
        tx = open(loc + '/text.md', encoding='utf8').read(); ks = open(loc + '/keys.md', encoding='utf8').read()
        for n in got:
            k = re.search(rf'(?ms)^## فصل {fa(n)} —.*?(?=^## |\Z)', ks); s = section(tx, n, 0)
            open(f'{loc}/read/{n:02d}.md', 'w', encoding='utf8').write((k[0] if k else '') + '\n\n' + s); print(f'فصل {n}: {loc}/read/{n:02d}.md ({len(s)} نویسه)')
        print(f'اول {loc}/GUIDE.md و بعد متن همان فصل را بخوان. نوشته برود در {loc}/src/NN.txt و شکل تازه (اگر لازم بود) در {loc}/figs.d/NN.py'); print(NOTE)
    elif cmd == 'shot':
        ns = [x for x in rest if x != '-l']; old = numbered(ROOT, i); [cover(loc, int(n)) for n in ns]; [clean(loc, int(n)) for n in ns if int(n) not in old]; build(loc, old); subprocess.run([sys.executable, loc + '/shot.py', *rest], cwd=loc, check=True); print('عکس‌ها:', *[f'{loc}/c{int(n)}.png' for n in ns])
    elif cmd == 'publish':
        ns = [int(en(x)) for x in rest]; tok = open(loc + '/.token').read()
        for n in ns:
            if not mine(loc, n): sys.exit(f'فایل فصل {n} نیست')
            cover(loc, n)
            if n not in numbered(ROOT, i): clean(loc, n)
        def f(w):
            cl = claims(w, i)
            for n in ns:
                if cl.get(n, tok) != tok: sys.exit(f'فصل {n} را الان چت دیگری در دست دارد')
                t = tempfile.mkdtemp(); [shutil.copy(x, t) for x in mine(loc, n)]; os.makedirs(D(w, i) + '/ch', exist_ok=True); ref(w, 'pack', t, D(w, i) + f'/ch/{n:02d}.bin')
                c = D(w, i) + f'/ch/{n:02d}.claim'; os.path.exists(c) and os.remove(c)
            t = tempfile.mkdtemp(); load(w, i, t); build(t, numbered(w, i)); return site(w, i, t, f'{i}: فصل ' + '، '.join(map(fa, ns)))
        retry(f); print('منتشر شد')
    elif cmd == 'release':
        def f(w):
            for n in rest:
                c = D(w, i) + f'/ch/{int(en(n)):02d}.claim'; os.path.exists(c) and os.remove(c)
            return f'{i}: آزاد کردن فصل ' + '، '.join(rest)
        retry(f)
    elif cmd in ('new', 'guide'):
        src = rest[0]
        def f(w):
            t = tempfile.mkdtemp()
            if cmd == 'new': assert not os.path.exists(D(w, i)), 'این کتاب از قبل هست'; ref(w, 'open', D(w, 'obgyn1-sum') + '/guide.bin', t); [os.remove(f'{t}/{x}') for x in os.listdir(t) if x not in ENGINE]
            [shutil.copy(f'{src}/{x}', t) for x in os.listdir(src) if os.path.isfile(f'{src}/{x}')]
            for x in ('book.json', 'chapters.json', 'GUIDE.md', 'text.md', 'keys.md', *ENGINE): assert os.path.exists(f'{t}/{x}'), x
            os.makedirs(D(w, i) + '/ch', exist_ok=True); ref(w, 'pack', t, D(w, i) + '/guide.bin')
            if not done(w, i): return f'{i}: دستور کار و متن کتاب'
            t2 = tempfile.mkdtemp(); load(w, i, t2); build(t2, numbered(w, i)); return site(w, i, t2, f'{i}: قالب و دستور کار')
        retry(f); print('ذخیره شد')
    else: sys.exit(__doc__)
def site(w, i, t, msg):
    B = json.load(open(t + '/book.json'))
    if B.get('into'):  # این فصل‌ها داخل یک کتاب دیگر منتشر می‌شوند (PLUS در tools/sumcopy.py)، نه جدا
        git('sparse-checkout', 'add', '/fonts.css', *['/books/' + b['file'] for b in json.load(open(w + '/books.json'))['books'] if b['id'] in B['into']], cwd=w)
        subprocess.run([sys.executable, w + '/tools/sumcopy.py', B['into'][0]], check=True, env=os.environ); return msg
    C = json.load(open(t + '/chapters.json')); k = len(done(w, i)); p = f"{t}/{B['file']}"
    subprocess.run([sys.executable, w + '/tools/sumshell.py', '-w', t + '/out.html', p, i, B['title'], B['meta']['color']], check=True)  # پوستهٔ مشترک: جلد، فهرست، هایلایت، خودت رو بسنج
    m = dict(B['meta'], id=i, title=B['title'], sub=f'هر {fa(len(C))} فصل' if k == len(C) else f'{fa(k)} فصل از {fa(len(C))}')
    subprocess.run([sys.executable, w + '/tools/lock.py', 'add-hidden', os.environ['REF_PIN'], p, json.dumps(m, ensure_ascii=False)], check=True); return msg
if __name__ == '__main__': main(sys.argv[1:])
