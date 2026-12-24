#!/usr/bin/env python3
"""«خودت رو بسنج» برای کتاب‌های جمع‌بندی، چند چت هم‌زمان. روش نوشتن سؤال‌ها: tools/sumshell/QUIZ.md
هر فصل فایل جدای خودش را در شاخهٔ quiz همین مخزن دارد، پس چت‌ها روی دست هم نمی‌نویسند و سایت هم با هر فصل دوباره ساخته نمی‌شود.
رمز شخصی از متغیر محیطی REF_PIN خوانده می‌شود و هیچ‌جا نوشته نمی‌شود.
  status [ID]          چه کتاب‌ها و فصل‌هایی آماده، در دست کار یا آزادند (پین نمی‌خواهد)
  start  ID next       فصل آزاد بعدی را رزرو می‌کند و متنش را در /home/claude/quiz/ID/read/N.md می‌گذارد
  start  ID 7          همان، برای یک فصل مشخص (شمارهٔ داخلی که status نشان می‌دهد)
  check  ID N          فایل /home/claude/quiz/ID/N.txt را کنترل می‌کند
  save   ID N          کنترل و ذخیره؛ با آخرین فصلِ کتاب، خود کتاب هم ساخته و منتشر می‌شود
  build  ID            همین الان سؤال‌های ذخیره‌شده را داخل کتاب می‌گذارد و منتشر می‌کند
  release ID N         پس دادن فصل
  view   ID N          عکس گوشی از بخش «خودت رو بسنج» همان فصل، از روی فایل محلی
"""
import glob, html as H, json, os, random, re, secrets, shutil, subprocess, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
BR, WORK, STALE = 'quiz', '/home/claude/quiz', 3 * 3600
en = lambda s: str(s).translate(str.maketrans('۰۱۲۳۴۵۶۷۸۹', '0123456789'))
fa = lambda s: str(s).translate(str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹'))


def git(*c, cwd=ROOT, check=True):
    r = subprocess.run(['git', *c], cwd=cwd, capture_output=True, text=True)
    if check and r.returncode: raise RuntimeError(' '.join(c[:3]) + ': ' + r.stderr[-600:])
    return r


def ref(*a): subprocess.run([sys.executable, HERE + '/ref.py', *a], check=True, env=os.environ)


def fetch(br):
    for _ in range(6):
        r = git('fetch', '-q', '--depth=1', 'origin', br, check=False)
        if not r.returncode: return git('rev-parse', 'FETCH_HEAD').stdout.strip()
        if re.search("couldn't find remote ref|not found", r.stderr): return None
        time.sleep(3 + random.random() * 5)
    raise RuntimeError(r.stderr)


class Tree:
    """نسخهٔ موقت از تازه‌ترین حالت یک شاخه؛ only: فقط همین مسیرها"""
    def __init__(s, br, only=None): s.br, s.only = br, only
    def __enter__(s):
        sha = fetch(s.br); s.w = tempfile.mkdtemp(); os.rmdir(s.w)
        if sha is None:  # بار اول: شاخهٔ خالی
            empty = subprocess.run(['git', 'commit-tree', git('hash-object', '-t', 'tree', '-w', '/dev/null').stdout.strip(), '-m', 'شاخهٔ سؤال‌های جمع‌بندی'], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip(); sha = empty
        git('worktree', 'add', '-q', '--no-checkout', '--detach', s.w, sha)
        if s.only: git('sparse-checkout', 'set', '--no-cone', *s.only, cwd=s.w)
        git('checkout', '-q', cwd=s.w); return s.w
    def __exit__(s, *a): git('worktree', 'remove', '--force', s.w, check=False); shutil.rmtree(s.w, ignore_errors=True)


def push(w, br, msg):
    git('add', '-A', '--sparse', '.', cwd=w)
    if not git('status', '--porcelain', cwd=w).stdout.strip(): return True
    git('commit', '-q', '-m', msg, cwd=w); r = git('push', '-q', 'origin', 'HEAD:refs/heads/' + br, cwd=w, check=False)
    if r.returncode and not re.search('reject|fetch first|non-fast|failed to push|429|lock', r.stderr): raise RuntimeError(r.stderr[-600:])
    return not r.returncode


def retry(br, fn, only=None):
    for i in range(12):
        with Tree(br, only) as w:
            m = fn(w)
            if m is None or push(w, br, m): return
        time.sleep(2 + random.random() * 5 * (i + 1))
    sys.exit('بعد از ۱۲ بار نشد؛ بعداً همین دستور را دوباره بزن')


# ---------- قالب سؤال‌ها ----------
LAT = re.compile(r"(?<![A-Za-z])(?:t|inv|del)\([0-9XYpq;.]+\)|S/β[⁰⁺]?|O157:H7|2,3-BPG|\((?:[A-Za-z][A-Za-z0-9 .,\-–/+'’&]*)\)|(?<![A-Za-z<&;0-9.])(?:[0-9]+(?:[.\-–/][0-9]+)*[ -]?)?[A-Za-z](?:[A-Za-z0-9.\-–/+'’&]| (?=[A-Za-z0-9]))*")
def inl(s):
    s = H.escape(s.strip(), quote=False); s = LAT.sub(lambda m: '<bdi dir="ltr">' + m[0].rstrip() + '</bdi>' + (' ' if m[0].endswith(' ') else ''), s)
    return re.sub(r'\*(.+?)\*', r'<b>\1</b>', s)


def parse(t):
    """# شمارهٔ بخش  /  Q سؤال = جواب  /  Q سؤال = جواب = توضیح خیلی کوتاه"""
    o, s, bad = [], 0, []
    for n, l in enumerate(t.split('\n'), 1):
        l = l.strip()
        if not l: continue
        if l[0] == '#': s = int(re.search(r'\d+', en(l))[0]); continue
        p = [x.strip() for x in l[2:].split(' = ')] if l.startswith('Q ') else []
        if len(p) not in (2, 3) or not all(p): bad.append(f'خط {n}: {l[:80]}'); continue
        o.append(dict(s=s, q=inl(p[0]), a=inl(p[1]), **({'w': inl(p[2])} if len(p) == 3 else {}), _=(n, p)))
    return o, bad


def collect(i):
    """{فصل: سؤال‌ها} برای یک کتاب؛ شاخه نباشد یعنی هنوز چیزی ساخته نشده"""
    if fetch(BR) is None: return {}
    r = {}
    with Tree(BR, [f'/b/{i}/']) as w:
        for f in sorted(glob.glob(f'{w}/b/{i}/*.bin')):
            t = tempfile.mkdtemp(); ref('open', f, t); n = int(os.path.basename(f)[:-4]); r[n] = [{k: v for k, v in q.items() if k != '_'} for q in parse(open(f'{t}/{n}.txt', encoding='utf8').read())[0]]; shutil.rmtree(t)
    return r


# ---------- متن فصل از روی خود کتاب منتشرشده ----------
def book(i):
    import lock, sumshell
    fetch('main'); d = json.loads(git('show', 'FETCH_HEAD:books.json').stdout); m = next((b for b in d['books'] if b['id'] == i), None)
    if not m: sys.exit(f'کتاب {i} در کتابخونه نیست؛ status را ببین')
    _, cat = lock.hidden(d, os.environ['REF_PIN']); k = lock.unb64(cat['s'])
    blob = subprocess.run(['git', 'show', 'FETCH_HEAD:books/' + m['file']], cwd=ROOT, capture_output=True, check=True).stdout
    import gzip; return sumshell.parts(gzip.decompress(lock.dec(lock.dec(k, lock.unb64(m['k'])), blob)).decode(), i), m


def plainmd(x):
    x = re.sub(r'<(svg|style|script|nav)\b.*?</\1>', '', x, flags=re.S); x = re.sub(r'<div class="qz.*?</div>', '', x, flags=re.S)
    x = re.sub(r'<button\b.*?</button>|<p>جواب رو اول حدس[^<]*</p>|<small>[^<]*</small>', '', x, flags=re.S); x = x.replace('</b><span>', '</b> → <span>').replace('</i>', '</i>. ').replace('</h4>', '</h4>\n').replace('</h3>', '</h3>\n')
    x = re.sub(r'<t[hd][^>]*>', ' | ', x); x = re.sub(r'<(?:h[3-5]|div class="sub2")[^>]*>', '\n### ', x); x = re.sub(r'<div class="(?:warn|warnline|dam)[^>]*>', '\n! دام: ', x); x = re.sub(r'<li[^>]*>', '\n- ', x)
    x = re.sub(r'<summary>', '\nQ ', x); x = re.sub(r'</summary>\s*<p>', ' = ', x); x = re.sub(r'<(?:br|p|div|tr|section|figcaption)\b[^>]*>', '\n', x)
    x = H.unescape(re.sub(r'<[^>]+>', '', x)); x = re.sub(r'\(س [۰-۹ ،تاو]+\)|\bس [۰-۹]+(?: (?:و|تا|،) [۰-۹]+)*\s*$', '', x, flags=re.M)
    return re.sub(r'\n\s*\n+', '\n', re.sub(r'[ \t\u2066-\u2069]+', ' ', x)).strip()


def span(L):
    """تعداد سؤال به اندازهٔ حجم متن فصل (نویسه): فصل کوتاه ۸ تا ۱۱، فصل میانه حدود ۲۰، بزرگ‌ترین فصل‌ها ۴۰"""
    hi = min(40, round(5 + L / 550)); return max(3, round(hi * .6)), hi


def chapter(d, n):
    import sumshell
    c = next((c for c in d['ch'] if c['n'] == n), None)
    if not c: sys.exit(f'فصل {n} در این کتاب نیست')
    a = d['arts']; x = sumshell.element(a, a.rindex('<article', 0, a.index(f'id="{d["p"]}{n}"'))); L = [s for s in c['s'] if not sumshell.isquiz(s[1])]; old = ''
    pos = [x.index(f'id="{s[0]}"') for s in c['s']] + [len(x)]; o = [f'# فصل {c["l"]}: {c["t"]}', '']
    for k, s in enumerate(c['s']):
        t = plainmd(x[x.rindex('<', 0, pos[k]):x.rindex('<', 0, pos[k + 1]) if k + 1 < len(c['s']) else pos[k + 1]])
        if s in L: o += [f'## {L.index(s) + 1}. {sumshell.plain(s[1])}', t, '']
        else: old = t
    size = len('\n'.join(o))
    if old: o += ['## سؤال‌های کوتاه نسخهٔ قبلی (خوب‌هایش را نگه دار)', old]
    return c, L, '\n'.join(o), span(size)


def check(i, n, quiet=False):
    f = f'{WORK}/{i}/{n}.txt'; M = json.load(open(f'{WORK}/{i}/.sec-{n}.json', encoding='utf8')); S, lo, hi = M['s'], M['lo'], M['hi']
    if not os.path.exists(f): sys.exit(f'فایل {f} نیست')
    Q, bad = parse(open(f, encoding='utf8').read()); err = list(bad); warn = []; seen = {}
    for q in Q:
        ln, p = q['_']; w = lambda s: len(re.sub(r'[*()]', '', s).split())
        if not 1 <= q['s'] <= len(S): err.append(f'خط {ln}: شمارهٔ بخش {q["s"]} وجود ندارد')
        if w(p[1]) > 12: err.append(f'خط {ln}: جواب {w(p[1])} کلمه است؛ حداکثر ۱۲')
        elif w(p[1]) > 7: warn.append(f'خط {ln}: جواب {w(p[1])} کلمه‌ای؛ کوتاه‌تر یا دو سؤال')
        if w(p[0]) > 24: warn.append(f'خط {ln}: سؤال {w(p[0])} کلمه است')
        if re.search(r'(سؤال|سوال|س) ?[۰-۹]+', p[0] + ' ' + p[1]): err.append(f'خط {ln}: شمارهٔ سؤال کتاب نباید بیاید')
        if p[1].strip('. ') in ('نه', 'بله', 'آره', 'خیر'): warn.append(f'خط {ln}: جواب بله یا نه است؛ سؤال را طوری بنویس که خود نکته جواب شود')
        k = re.sub(r'[\s\u200c؟*]', '', p[0])
        if k in seen: err.append(f'خط {ln}: تکرار خط {seen[k]}')
        seen[k] = ln
    cnt = [sum(q['s'] == k for q in Q) for k in range(1, len(S) + 1)]
    for k, c in enumerate(cnt, 1):
        if not c: warn.append(f'بخش {k} ({S[k - 1]}) سؤالی ندارد؛ فقط اگر واقعاً نکتهٔ پرسیدنی ندارد همین‌طور بماند')
    if not lo <= len(Q) <= hi: err.append(f'{len(Q)} سؤال برای حجم این فصل ' + ('کم' if len(Q) < lo else 'زیاد') + f' است؛ {lo} تا {hi}. ' + ('' if len(Q) < lo else 'بدیهی‌ها و کم‌اهمیت‌ها را بردار'))
    if [q['s'] for q in Q] != sorted(q['s'] for q in Q): err.append('بخش‌ها باید به ترتیب خود فصل باشند')
    for x in warn[:15]: print('بهتر است:', x)
    if err: print('\n'.join(err)); sys.exit('ذخیره نشد؛ اول این‌ها را درست کن')
    print(f'فصل {n}: {len(Q)} سؤال، هر بخش: ' + ' '.join(map(str, cnt))); return Q


def claims(w, i): return {int(os.path.basename(f)[:-6]): open(f).read().split() for f in glob.glob(f'{w}/b/{i}/*.claim')}
def done(w, i): return {int(os.path.basename(f)[:-4]) for f in glob.glob(f'{w}/b/{i}/*.bin')}
def live(w, i): return {n for n, (t, _) in claims(w, i).items() if time.time() - int(t) < STALE}
def tok(i):
    p = f'{WORK}/{i}/.token'; os.makedirs(f'{WORK}/{i}/read', exist_ok=True)
    if not os.path.exists(p): open(p, 'w').write(secrets.token_hex(6))
    return open(p).read()


def build(i):
    import sumcopy
    fetch('main'); L = json.loads(git('show', 'FETCH_HEAD:books.json').stdout)['books']; m = next(b for b in L if b['id'] == i); src = sumcopy.B.get(i, {}).get('src'); own = [b['file'] for b in L if b['id'] == src]
    def f(w):
        subprocess.run([sys.executable, w + '/tools/sumshell.py', i], check=True, env=os.environ)
        if own: subprocess.run([sys.executable, w + '/tools/inquiz.py', i], check=True, env=os.environ)  # همان سؤال‌ها داخل جمع‌بندیِ خود کتاب
        return f'{i}: خودت رو بسنج'
    retry('main', f, ['/tools/*.py', '/tools/sumshell/', '/refs/author.bin', '/refs/share.bin', '/exams/books.json', '/books.json', '/books/' + m['file'], *('/books/' + x for x in own)]); print('کتاب با سؤال‌های تازه منتشر شد')


def main(a):
    import motifs
    if not a or a[0] not in ('status', 'start', 'check', 'save', 'build', 'release', 'view'): sys.exit(__doc__)
    cmd, i = a[0], a[1] if len(a) > 1 else None
    if cmd == 'status':
        fetch('main'); T = {b['id']: b['title'] for b in json.loads(git('show', 'FETCH_HEAD:books.json').stdout)['books']}
        with Tree(BR) as w:
            for x in [i] if i else motifs.M:
                p = f'{w}/b/{x}/total'; t = open(p).read() if os.path.exists(p) else '؟'; d, l = done(w, x), live(w, x)
                print(f"{x:<12} {T.get(x, '')}: {len(d)} فصل از {t} آماده" + (f'، در دست کار: {" ".join(map(str, sorted(l)))}' if l else '') + (f'، آماده‌ها: {" ".join(map(str, sorted(d)))}' if i and d else ''))
        return
    if i not in motifs.M: sys.exit('شناسه‌ها: ' + ' '.join(motifs.M))
    if cmd == 'build': return build(i)
    if cmd == 'start':
        d, m = book(i); N = [c['n'] for c in d['ch']]; got = []; k = tok(i)
        def f(w):
            busy = done(w, i) | live(w, i); os.makedirs(f'{w}/b/{i}', exist_ok=True); open(f'{w}/b/{i}/total', 'w').write(str(len(N)))
            if a[2] == 'next':
                fr = [n for n in N if n not in busy]
                if not fr: got[:] = []; return None
                got[:] = [fr[0]]
            else:
                got[:] = [int(en(a[2]))]
                if got[0] in live(w, i) and claims(w, i)[got[0]][1] != k: sys.exit('این فصل الان دست چت دیگری است')
            open(f'{w}/b/{i}/{got[0]}.claim', 'w').write(f'{int(time.time())} {k}'); return f'{i}: رزرو {got[0]}'
        retry(BR, f, [f'/b/{i}/'])
        if not got: return print('فصل آزادی نمانده. اگر status نشان می‌دهد همه آماده‌اند، کار این کتاب تمام است.')
        n = got[0]; c, L, t, (lo, hi) = chapter(d, n); import sumshell
        open(f'{WORK}/{i}/read/{n}.md', 'w', encoding='utf8').write(t); json.dump(dict(s=[sumshell.plain(s[1]) for s in L], lo=lo, hi=hi), open(f'{WORK}/{i}/.sec-{n}.json', 'w', encoding='utf8'), ensure_ascii=False)
        return print(f"فصل {n} ({c['l']}: {c['t']}) مال این چت شد. {len(L)} بخش، {lo} تا {hi} سؤال.\nبخوان: {WORK}/{i}/read/{n}.md\nبنویس: {WORK}/{i}/{n}.txt")
    n = int(en(a[2])); f0 = f'{WORK}/{i}/{n}.txt'
    if cmd == 'check': check(i, n)
    elif cmd == 'view':
        import sumshell; from playwright.sync_api import sync_playwright
        d, m = book(i); src = json.dumps({k: v for k, v in d.items() if k not in ('css', 'arts', 'extra')}); Q = {n: [{k: v for k, v in q.items() if k != '_'} for q in check(i, n)]}
        import lock; p = f'{WORK}/{i}/view.html'; page = f'<style id="sx-book">{d["css"]}</style><!--sx:arts-->{d["arts"]}<!--/sx:arts--><!--sx:extra-->{d["extra"]}<!--/sx:extra--><script id="sx-src" type="application/json">{src}</script>'
        open(p, 'w', encoding='utf8').write(sumshell.dress(page, i, m['title'], m['color'], Q))
        with sync_playwright() as pw:
            b = pw.chromium.launch(); g = b.new_page(viewport={'width': 412, 'height': 900}); g.goto('file://' + p); g.wait_for_selector('html.sx-rdy', state='attached'); g.click('.sx-tt1'); g.click(f'.sx-dl [data-c="{n}"]'); g.click(f'.sx-dl [data-s="sxq{n}"]'); g.wait_for_timeout(500)
            g.click('[data-f="ans"]'); g.locator(f'#sxq{n}').screenshot(path=p[:-4] + 'png'); b.close()
        print('عکس:', p[:-4] + 'png')
    elif cmd == 'release':
        def f(w): p = f'{w}/b/{i}/{n}.claim'; os.path.exists(p) and os.remove(p); return f'{i}: آزاد کردن {n}'
        retry(BR, f, [f'/b/{i}/'])
    elif cmd == 'save':
        check(i, n); fin = []; k = tok(i)
        def f(w):
            c = claims(w, i).get(n)
            if c and c[1] != k and time.time() - int(c[0]) < STALE: sys.exit('این فصل الان دست چت دیگری است')
            t = tempfile.mkdtemp(); shutil.copy(f0, t); ref('pack', t, f'{w}/b/{i}/{n}.bin'); shutil.rmtree(t); p = f'{w}/b/{i}/{n}.claim'; os.path.exists(p) and os.remove(p)
            fin[:] = [len(done(w, i)) >= int(open(f'{w}/b/{i}/total').read())]; return f'{i}: فصل {n}'
        retry(BR, f, [f'/b/{i}/']); print('ذخیره شد')
        if fin[0]: print('همهٔ فصل‌های این کتاب آماده شد'); build(i)


if __name__ == '__main__': sys.path.insert(0, HERE + '/sumshell'); main(sys.argv[1:])
