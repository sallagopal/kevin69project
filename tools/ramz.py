#!/usr/bin/env python3
"""زنجیرهٔ رمز: چند چت هم‌زمان رمزهای یک کتاب را می‌سازند. هر مبحث فقط دست یک چت است و هر پیام فقط یک خونه (یک رمز کوچک) ساخته می‌شود.
همه‌چیز در شاخهٔ ramz همین مخزن است، نه main، تا سایت کتابخونه با هر رمز دوباره ساخته نشود. متن‌ها قفل‌اند و رمز شخصی از متغیر REF_PIN خوانده می‌شود.
  chain add|rm ID ... | list | next   فهرست کتاب‌های زنجیره (پین نمی‌خواهد)
  low ID FILE.json                    غربال: فهرست شناسهٔ نکته‌های کم‌سؤال، مثل ["۱۱۴ الف"]. ساخته‌شده‌ها در کتاب جمع می‌شوند، ساخته‌نشده‌ها از صف به بخش «بدون رمز» می‌روند
                                      (chain add تا غربالِ کتاب ثبت نشده باشد شروع نمی‌کند؛ روش کار: tools/triage.md)
  approve ID [OUT.json]               نکته‌های صف که Salla هنوز ندیده یا انتخاب نکرده؛ با OUT.json فهرستشان به شکل ورودی tools/review/choose.py نوشته می‌شود
  approve ID KEPT.json [MAP.json]     ثبت انتخاب‌های او. KEPT: موردهایی که روی صفحه ✓ خورده‌اند [{"id","q","text"}]؛ MAP: {"شناسهٔ خونه": "شناسهٔ مورد"} برای خونه‌هایی که متنشان عوض شده یا شکسته‌اند
                                      (chain add تا همهٔ خونه‌ها انتخاب خودِ او نباشند شروع نمی‌کند؛ هر تغییر صف، ثبت را از نو می‌سنجد)
  howto [critic]                      دستور کار کارگر؛ با critic دستور کار روش «منتقدِ جدا» (پین نمی‌خواهد)
  relay N ok|no | relay log           ثبت/دیدنِ این‌که کارگر N توانست چت بعدی را صدا بزند
  watch help | ids … | start | stop   نگهبان: یک چت ارزان که هر وقت جای خالی پیدا شد کارگر اجرا می‌کند (پین نمی‌خواهد؛ دستور کارش: watch help)
  howto end                           دستور کار روش آزمایشیِ «منتقدِ آخر مبحث» (پین نمی‌خواهد)
  endcritic ID مبحث …                 این مبحث‌های دست‌نخورده با روش «منتقدِ آخر مبحث» ساخته شوند (آزمایش Salla، 2026-12-25؛ بقیهٔ صف عوض نمی‌شود)
  draft ID FILE.json [شناسه …]        روش آخر مبحث: همهٔ رمزهای مبحث را می‌سنجد (بلندی، برخورد قلاب) و برگهٔ منتقد را می‌سازد؛ با شناسه فقط برای رمزهای اصلاح‌شده
  putall ID FILE.json                 ثبت پشت‌سرهمِ همهٔ خونه‌های همان فایل
  use ID '{…}'                        ثبت مصرف توکنِ چتِ همین مبحث، برای مقایسهٔ روش‌ها | use ID برای دیدن
  critic N                            N مبحثِ بعدی که برداشته می‌شوند با روش «منتقدِ جدا» ساخته شوند (۰ یعنی هیچ)
  prompt N                            متن کار زمان‌بندی‌شدهٔ «زنجیرهٔ رمز N» (پین نمی‌خواهد)
  status ID                           وضعیت مبحث‌ها (پین نمی‌خواهد)
  first ID [مبحث …]                   مبحث‌هایی که کارگرهای بعدی اول از همه بردارند (برای آزمون روی مبحث‌های مشخص)؛ بدون مبحث یعنی خالی کردن فهرست
  take ID [مبحث]                      رزرو یک مبحث آزاد و ساختن پوشهٔ کار در /home/claude/ramz-work/ID؛ خط آخرش می‌گوید کدام دستور کار خوانده شود
  next ID                             خونهٔ بعدیِ مبحثِ همین چت، با قلاب‌های تازهٔ بقیهٔ چت‌ها
  plan ID FILE.json                   عوض کردن خونه‌های ساخته‌نشدهٔ همین مبحث (تیتر، شکستن، یکی کردن): [{"from":["۵۹ ت"],"q","text","tag"}]
  hook ID کلمه …                      پیش از فرستادن رمز برای منتقد: این کلمه‌ها قبلاً در این کتاب برای چیز دیگری خرج شده‌اند یا نه
  put ID FILE.json                    ثبت یک خونه: {"slot","ramz","key","hooks":[{"w","m"}],"state":"ok|weak|none","note","same":[],"near":[],"long"}
  fix ID FILE.json                    عوض کردن یک رمزِ ثبت‌شده که Salla رد کرده: {"slot","ramz","key","hooks","note","why","same":[],"near":[]}؛ رمز قبلی با دلیل رد در همان خونه نگه داشته می‌شود و کتاب کتابخونه تازه می‌شود
  release ID                          پس دادن مبحث (خونه‌های ساخته‌شده می‌مانند)
  new ID DIR | guide ID DIR           کتاب تازه / عوض کردن صف و دستور کار (DIR: queue.json، GUIDE.md، hooks.json)
  add ID FILE.json                    اضافه کردن مبحث تازه به ته صف، بدون دست زدن به قبلی‌ها: [{"title","group","slots":[{"q","text","tag"}],"needs":[],"notes":[]}]؛ شماره و شناسه را خودش می‌دهد
  init DIR                            نوشتن howto.md و prompt.txt مشترک در شاخه
  collect ID OUT.md                   همهٔ رمزهای ساخته‌شده در یک فایل
  book ID                             ساختن کتاب رمز درس از مبحث‌های تمام‌شده و گذاشتنش در بخش مخفی کتابخونه (put با تمام شدن هر مبحث خودش این کار را می‌کند)
  lesson ID FILE.md                   اضافه کردن درس یا ردِ تازهٔ همین کتاب به GUIDE.md (کارگرها از نوبت بعد می‌بینند)
"""
import contextlib, glob, hashlib, io, json, os, random, re, secrets, shutil, subprocess, sys, tempfile, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BR, WORK = 'ramz', '/home/claude/ramz-work'
STALE = 100 * 60  # رزروی که این‌قدر تازه نشده مرده حساب می‌شود. سقف حساب ۱۰۰ اجرای زمان‌بندی‌شده در ساعت است و چت ممکن است تا یک ساعت منتظر «بعدی» بماند
LIVE = 5          # سقف چت‌های هم‌زمان زنجیره. حساب در ساعت ۱۰۰ اجرای زمان‌بندی‌شده دارد و هر «بعدی» یک اجراست؛ با چت بیشتر، سقف زود پر می‌شود و همه تا ساعت بعد وسط کار می‌ایستند
STALE_C = 25 * 60  # مبحثِ روش منتقد هر چند دقیقه یک خونه ثبت می‌کند؛ اگر ۲۵ دقیقه خبری نشد یعنی آن چت مرده است
CRIT = 10         # قفل‌شده به خواستهٔ Salla (2026-12-23) برای همهٔ درس‌ها: همیشه حداکثر ۱۰ چت هم‌زمان با روش «منتقدِ جدا». بدون حرف خودش عوض نشود
NEWHOOK = {'neuro'}   # خواستهٔ Salla (2026-12-25): روش تازهٔ قلاب (فهرست کوچکِ همان مبحث، کارت قلاب ثابت، چک صدایی) فقط برای نورولوژی. درس‌های دیگر مثل قبل می‌مانند تا خودش بگوید
MAXW = 16         # بالای این تعداد کلمه یعنی خونه هنوز باید بشکند
en = lambda s: str(s).translate(str.maketrans('۰۱۲۳۴۵۶۷۸۹', '0123456789'))
fa = lambda s: str(s).translate(str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹'))
LET = 'الف ب پ ت ث ج چ ح خ د ذ ر ز ژ س ش ص ض ط ظ ع غ ف ق ک گ ل م ن و ه ی'.split()
cells = lambda q, O: O.get('plan') or q['slots']   # نقشه‌ای که خودِ کارگر برای مبحث کشیده، اگر کشیده باشد
norm = lambda s: re.sub(r'[\s\u200c\u064b-\u0652ِ]+', '', str(s)).replace('ي', 'ی').replace('ك', 'ک')
def git(*c, cwd=ROOT, check=True):
    r = subprocess.run(['git', *c], cwd=cwd, capture_output=True, text=True)
    if check and r.returncode: raise RuntimeError(' '.join(c[:3]) + ': ' + r.stderr[-600:])
    return r
def ref(*a): subprocess.run([sys.executable, os.path.join(ROOT, 'tools/ref.py'), *a], check=True, env=os.environ)
def pin():
    if not os.environ.get('REF_PIN'): sys.exit('REF_PIN تنظیم نشده')
class Tree:
    """نسخهٔ موقت از تازه‌ترین شاخهٔ ramz"""
    def __enter__(s):
        for i in range(6):
            r = git('fetch', '-q', '--depth=1', 'origin', BR, check=False)
            if not r.returncode: break
            if re.search("couldn't find remote ref|not found", r.stderr): sys.exit('شاخهٔ ramz هنوز ساخته نشده (init)')
            time.sleep(3 + random.random() * 5)
        else: raise RuntimeError(r.stderr)
        s.w = tempfile.mkdtemp(); os.rmdir(s.w)
        git('worktree', 'add', '-q', '--detach', s.w, git('rev-parse', 'FETCH_HEAD').stdout.strip()); return s.w
    def __exit__(s, *a): git('worktree', 'remove', '--force', s.w, check=False); shutil.rmtree(s.w, ignore_errors=True)
def push(w, msg):
    git('add', '-A', '.', cwd=w)
    if not git('status', '--porcelain', cwd=w).stdout.strip(): return True
    git('-c', 'user.name=ramz', '-c', 'user.email=ramz@local', 'commit', '-q', '-m', msg, cwd=w)
    r = git('push', '-q', 'origin', 'HEAD:' + BR, cwd=w, check=False)
    if r.returncode and not re.search('reject|fetch first|non-fast|failed to push|429|lock', r.stderr): raise RuntimeError(r.stderr[-600:])
    return not r.returncode
def retry(fn):
    for i in range(15):
        with Tree() as w:
            m = fn(w)
            if m is None or push(w, m): return
        time.sleep(1 + random.random() * 4 * (i + 1))
    sys.exit('بعد از ۱۵ بار نشد؛ همین دستور را دوباره بزن')
B = lambda w, i: os.path.join(w, 'b', i)
T = lambda w, i, t, x: os.path.join(w, 'b', i, 't', f'{t}.{x}')
def rj(p, d=None): return json.load(open(p, encoding='utf8')) if os.path.exists(p) else d
def wj(p, o): os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(o, open(p, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
def index(w, i):
    x = rj(B(w, i) + '/index.json')
    if not x: sys.exit(f'کتاب {i} پیدا نشد')
    return x
def dn(w, i, t): p = T(w, i, t, 'n'); return int(open(p).read()) if os.path.exists(p) else 0
def mode(w, i, t):
    """روش مبحث: critic (منتقد برای هر خونه)، end (یک منتقد آخر مبحث) یا خالی («بعدی»)"""
    p = T(w, i, t, 'mode'); return (open(p).read().strip() or 'critic') if os.path.exists(p) else ''
def claim(w, i, t):
    p = T(w, i, t, 'claim')
    if not os.path.exists(p): return None
    a, k = open(p).read().split(); return int(a), k
def state(w, i):
    X = index(w, i); S = {}
    for t in X['order']:
        d, c = dn(w, i, t), claim(w, i, t)
        S[t] = dict(n=X['n'][t], done=d, live=bool(c) and time.time() - c[0] < (STALE_C if mode(w, i, t) == 'critic' else STALE) and d < X['n'][t], tok=c[1] if c else None)
    for t in X['order']: S[t]['blocked'] = any(S[b]['done'] < k for b, k in X.get('needs', {}).get(t, {}).items())
    base = {b for v in X.get('needs', {}).values() for b in v}
    for t in X['order']: S[t]['base'] = t in base  # مبحثی که بقیه منتظرش‌اند زودتر برداشته می‌شود
    return X, S
def free(S): return sorted([t for t, s in S.items() if s['done'] < s['n'] and not s['live'] and not s['blocked']], key=lambda t: (S[t]['done'] == 0, not S[t]['base'], int(t)))
def unpack(p, cache=None):
    """فایل قفل‌دار را باز می‌کند و فایل‌هایش را به شکل دیکشنری برمی‌گرداند"""
    h = hashlib.sha1(open(p, 'rb').read()).hexdigest(); c = cache and os.path.join(cache, h + '.json')
    if c and os.path.exists(c): return rj(c)
    d = tempfile.mkdtemp(); ref('open', p, d); o = {f: open(os.path.join(d, f), encoding='utf8').read() for f in os.listdir(d)}; shutil.rmtree(d)
    if c: wj(c, o)
    return o
def pack(files, p):
    d = tempfile.mkdtemp()
    for f, s in files.items(): open(os.path.join(d, f), 'w', encoding='utf8').write(s)
    ref('pack', d, p); shutil.rmtree(d)
def out(w, i, t, cache=None):
    p = T(w, i, t, 'bin'); return json.loads(unpack(p, cache)['out.json']) if os.path.exists(p) else {'slots': []}
def registry(w, i, G, cache, skip=None):
    """همهٔ قلاب‌های خرج‌شدهٔ کتاب: ثابت‌ها + هر خونه‌ای که تا حالا ثبت شده"""
    R = [dict(h, src='ثابت') for h in json.loads(G.get('hooks.json', '[]'))]
    for p in sorted(glob.glob(B(w, i) + '/t/*.bin')):
        t = os.path.basename(p)[:-4]
        if t == skip: continue
        for s in json.loads(unpack(p, cache)['out.json'])['slots']: R += [dict(h, src=s['slot']) for h in s.get('hooks', [])]
    return R
CARDS = os.path.join(ROOT, 'tools/ramz-hooks.json')
STOP = {norm(x) for x in 'بیماری بیمار درمان دارو داروها اختلال علائم علامت نشانه پاسخ مغزی عصبی وریدی تزریق خوراکی می‌شود می‌شه می‌کند می‌کنه می‌گیره می‌دهد می‌ده داده دیده بودن شدن کردن رفتن آمدن همان همون یعنی برای بعد قبل قطع هفته ساعت روزه حالت نوعی بالا پایین بالای طبیعی مثبت منفی بیشتر کمتر سالم مختل شایع شدید خفیف مزمن افزایش کاهش رفتن بودنِ سرِ مدت شمارش آنتی‌بیوتیک'.split()}
split = lambda s: [x for x in (norm(y) for y in re.split(r'[\s،؛:.!؟?()«»/\-–—=+]+', str(s))) if x]
toks = lambda s: {x for x in split(s) if len(x) >= 4 and x not in STOP}
grams = lambda s: (lambda W: {''.join(W[a:b]) for a in range(len(W)) for b in range(a + 1, min(a + 3, len(W)) + 1)})(split(s))
def cards(): return {norm(k): v for k, v in (rj(CARDS, {}) or {}).items() if isinstance(v, dict)}
def clash(hooks, R, same=(), near=(), sound=True):
    """برخورد قلاب. یکی: همان کلمه قبلاً برای چیز دیگری خرج شده. دو (2026-12-25، از حرف Salla دربارهٔ «تا کسی» کنار «تاکسی»): کلمهٔ تازه صدای یک قلاب ثابت را در خودش دارد ولی چیز دیگری را می‌رساند"""
    bad = []
    for h in hooks:
        for r in R:
            if norm(h['m']) == norm(r['m']): continue
            if norm(h['w']) == norm(r['w']):
                if h['w'] not in same: bad.append(f"«{h['w']}» قبلاً برای «{r['m']}» خرج شده ({r['src']})")
            elif sound and r['src'] == 'ثابت' and norm(r['w']) in grams(h['w']) and h['w'] not in near and h['w'] not in same:
                bad.append(f"«{h['w']}» صدای «{r['w']}» را دارد که قلاب ثابتِ «{r['m']}» است")
    return sorted(set(bad))
def hooks_md(R, text):
    """خواستهٔ Salla برای کم شدن مصرف (2026-12-25): کارگر به‌جای همهٔ قلاب‌های کتاب فقط آن‌هایی را می‌گیرد که به متن همین مبحث می‌خورند. برخورد با بقیهٔ کتاب را ابزار می‌گیرد (hook و put).
    از رأی خودش روی ۲۶ رمز نورولوژی: قلاب ثابت اجباری نیست و فقط در معنی روزمرهٔ خودش می‌آید؛ کلمه‌های قبلیِ غیرثابت هم فقط پیشنهادند، نه قالب"""
    C = cards(); nt = norm(text); T = toks(text); fx, sp, seen = [], [], set()
    for h in R:
        k = (norm(h['w']), norm(h['m']))
        if k in seen: continue
        if h['src'] == 'ثابت':
            c = C.get(norm(h['w']), {})
            if any(norm(x) in nt for x in [h['m']] + c.get('alt', [])): seen.add(k); fx.append(f"- {h['w']} = {h['m']}." + (' ' + c['use'] if c.get('use') else ''))
        elif toks(h['m']) & T: seen.add(k); sp.append(f"- {h['w']} = {h['m']} ({h['src']})")
    return '\n'.join(['# قلاب‌های مربوط به این مبحث', '',
        'این فایل فقط چیزهایی را دارد که به متن همین مبحث می‌خورند، نه همهٔ قلاب‌های کتاب. کلمه‌ای که در این کتاب برای چیز دیگری خرج شده دوباره خرج نمی‌شود و این را ابزار می‌گیرد: پیش از فرستادن هر رمز برای منتقد، قلاب‌های تازه‌اش را با `python3 tools/ramz.py hook ID کلمه …` بسنج.', '',
        '## قلاب‌های ثابتی که چیزشان در این مبحث هست', '',
        'قلاب ثابت اجباری نیست. فقط وقتی می‌آید که در معنی روزمرهٔ خودش در صحنه بنشیند و شخصیتش به صحنه بخورد. اگر ننشست، آن چیز با اسم خودش یا با صدای تازه‌ای از اسمش می‌آید.', '',
        '\n'.join(fx) or 'چیزی نیست.', '',
        '## کلمه‌هایی که پیش‌تر برای چیزهای همین مبحث ساخته شده‌اند', '',
        'این‌ها هم اجباری نیستند. در خونه‌های کنار هم، یک‌دست بودنِ کلمه کمک می‌کند فرق‌ها دیده شوند؛ ولی اگر در دنیای همین رمز طبیعی ننشست قلاب تازه بساز، و یک تصویر قالبِ تکراریِ چند مبحث نشود.', '',
        '\n'.join(sp) or 'چیزی نیست.', ''])
def sect(txt, head):
    """متن یک بخشِ «## head…» از یک فایل مارک‌داون، بدون خودِ تیتر"""
    m = re.search(r'^## ' + re.escape(head) + r'[^\n]*\n(.*?)(?=^## |\Z)', txt, re.S | re.M); return m[1].strip() if m else ''
SKILL_BATCH = '/root/.claude/skills/synced/*/ramz-sazi/batch.md'
def critic_file(w, G, new=False):
    """همهٔ چیزی که منتقدِ جدا برای نقد لازم دارد در یک فایل (خواستهٔ Salla برای کم شدن مصرف، 2026-12-25). هیچ متنی بازنویسی نمی‌شود: هر سه بخش عینِ منبع خودشان‌اند. تنها خطِ ساختهٔ ابزار، فهرست کلمه‌های قلاب ثابتِ همین کتاب زیر بخش ۱ است (2026-12-25)"""
    hc = w + '/howto-critic.md'; ask = sect(open(hc, encoding='utf8').read(), 'پرسش‌های نقد') if os.path.exists(hc) else ''
    b = sorted(glob.glob(SKILL_BATCH)); eight = sect(open(b[0], encoding='utf8').read(), 'هشت سؤال') if b else ''
    miss = 'این بخش این‌جا نیامد؛ خودت از فایل اصلی بخوان: '
    return '\n'.join(['# ترازوی نقد', '', 'این فایل را ابزار برای منتقد می‌سازد و هر سه بخشش عینِ منبع اصلی است. همه‌اش را بخوان.', '',
        '## ۱. پرسش‌های نقد', '', ask or miss + 'بخش «پرسش‌های نقد» در خروجی python3 tools/ramz.py howto critic', '',
        *(['قلاب‌های ثابت این کتاب (برای بخش «قلاب در این کتاب» در بخش ۳): ' + '، '.join(dict.fromkeys(h['w'] for h in json.loads(G.get('hooks.json', '[]')))) + '.', ''] if new else []),
        '## ۲. هشت سؤالِ batch.md (از اسکیل رمزسازی)', '', eight or miss + 'بخش «هشت سؤال» بالای فایل batch.md در پوشهٔ اسکیل (ls ' + SKILL_BATCH + ')', '',
        '## ۳. دستور کار همین کتاب (الگو، حرف‌های Salla، ردشده‌ها و درس‌ها)', '', re.sub(r'^#', '###', G['GUIDE.md'].strip(), flags=re.M), ''])
def view(w, i, t, tok):
    """پوشهٔ کار همین چت را از روی تازه‌ترین نسخه می‌سازد و خونهٔ بعدی را چاپ می‌کند"""
    loc = f'{WORK}/{i}'; cache = loc + '/.cache'; os.makedirs(cache, exist_ok=True)
    G = unpack(B(w, i) + '/guide.bin', cache); Q = {x['n']: x for x in json.loads(G['queue.json'])['topics']}; q = Q[t]; O = out(w, i, t, cache); built = {s['slot']: s for s in O['slots']}
    wj(loc + '/.state', dict(topic=t, tok=tok)); open(loc + '/GUIDE.md', 'w', encoding='utf8').write(G['GUIDE.md'])
    open(loc + '/critic.md', 'w', encoding='utf8').write(critic_file(w, G, i in NEWHOOK))   # فقط برای منتقد؛ کارگر همه‌اش را از جای خودش خوانده
    L = [f"# مبحث {fa(t)}. {q['title']}", '', f"بخش: {q.get('group', '')}", '']
    if q.get('notes'): L += ['## یادداشت‌های این مبحث'] + ['- ' + x for x in q['notes']] + ['']
    L += ['## خونه‌ها']; nxt = None
    for s in cells(q, O):
        b = built.get(s['id']); L.append(f"- **{s['id']}. {s['q']}** {s['text']} 〔{s['tag']}{'، شاید رمز نخواهد' if s.get('maybe') else ''}〕")
        if s.get('was'): L.append('  - تیتر قبلی: ' + '؛ '.join(s['was']))
        if b: L += [f"  - ساخته شد ({b['state']}): {b.get('ramz') or 'رمز نمی‌خواهد'}", f"  - کلید: {b.get('key', '')}"]
        elif not nxt: nxt = s; L.append('  - ← نوبت همین خونه است')
    open(loc + '/topic.md', 'w', encoding='utf8').write('\n'.join(L) + '\n')
    X = index(w, i); bs = []
    for b in X.get('needs', {}).get(t, {}):
        ob = {s['slot']: s for s in out(w, i, b, cache)['slots']}
        for s in cells(Q[b], out(w, i, b, cache)):
            if s['id'] in ob: bs += [f"- **{s['id']}. {s['q']}** {s['text']}", f"  - رمز پایه: {ob[s['id']].get('ramz') or 'رمز نمی‌خواهد'}", f"  - کلید: {ob[s['id']].get('key', '')}"]
    open(loc + '/bases.md', 'w', encoding='utf8').write('# رمزهای پایه‌ای که این مبحث به آن‌ها تکیه دارد\n\nاین‌ها دوباره رمز نمی‌شوند؛ فقط در کلید به همان قلاب اشاره می‌شود.\n\n' + ('\n'.join(bs) or 'این مبحث پایه ندارد.') + '\n')
    R = registry(w, i, G, cache, skip=t)
    txt = ' '.join([q['title']] + list(q.get('notes') or []) + [x['q'] + ' ' + x['text'] for x in cells(q, O)] + bs)
    open(loc + '/hooks.md', 'w', encoding='utf8').write(hooks_md(R, txt) if i in NEWHOOK else '# قلاب‌های خرج‌شدهٔ این کتاب\n\nهر کلمه فقط برای همان معنی دوباره می‌آید. کلمه‌ای که این‌جا هست برای چیز دیگری خرج نمی‌شود.\n\n' + '\n'.join(f"- {h['w']} = {h['m']} ({h['src']})" for h in R) + '\n')
    if nxt:
        open(loc + '/next.txt', 'w', encoding='utf8').write(f"{nxt['id']}\n{nxt['q']}\n{nxt['text']}\n{nxt['tag']}\n")
        print(f"مبحث {fa(t)}: {q['title']} ({fa(len(built))} خونه از {fa(len(cells(q, O)))} ساخته شده)\nخونهٔ این پیام: {nxt['id']}. {nxt['q']}\nمتن: {nxt['text']}\nشاخه: {nxt['tag']}{'، شاید رمز نخواهد' if nxt.get('maybe') else ''}\nپوشهٔ کار: {loc} (GUIDE.md، topic.md، bases.md، hooks.md)")
    else: print(f"مبحث {fa(t)} تمام شد ({fa(len(cells(q, O)))} خونه). در این چت مبحث دیگری برندار.")
    return nxt
def triage(w, i, ids):
    """نکته‌های کم‌سؤال: خونهٔ ساخته‌شده فقط نشان می‌خورد (low.json)، خونهٔ ساخته‌نشده از slots به low همان مبحث می‌رود و شناسه‌ها از نو چیده می‌شوند. هیچ متنی پاک نمی‌شود"""
    G = unpack(B(w, i) + '/guide.bin'); Q = json.loads(G['queue.json']); X = index(w, i); ids = set(ids); built = set((rj(B(w, i) + '/low.json') or {}).get('slots', [])); seen, mp = set(), {}
    need = {b for q in Q['topics'] for b in q.get('needs', [])}
    for q in Q['topics']:
        O = out(w, i, q['n']); have = {s['slot'] for s in O['slots']}; C = {s['id'] for s in cells(q, O)}; hit = ids & (C | have); seen |= hit; built |= hit & have; move = hit - have
        if not move: continue
        if have or O.get('plan'): sys.exit(f"مبحث {q['n']} نیمه‌کاره است؛ خونهٔ ساخته‌نشده‌اش را نمی‌شود جابه‌جا کرد: " + '، '.join(sorted(move)))
        if move & need: sys.exit('این خونه‌ها پایهٔ مبحث دیگری‌اند و باید بمانند: ' + '، '.join(sorted(move & need)))
        if len(move) == len(q['slots']): sys.exit(f"همهٔ خونه‌های مبحث {q['n']} کم‌سؤال شده‌اند؛ دست‌کم یکی بماند")
        q['low'] = q.get('low', []) + [dict(q=s['q'], text=s['text']) for s in q['slots'] if s['id'] in move]; q['slots'] = [s for s in q['slots'] if s['id'] not in move]
        for k, s in enumerate(q['slots']):
            d = f"{fa(q['n'])} {LET[k]}"
            if d != s['id']: mp[s['id']] = d
        X['n'][q['n']] = len(q['slots'])
    if ids - seen: sys.exit('این شناسه‌ها در کتاب نیستند: ' + '، '.join(sorted(ids - seen)))
    if mp:  # هر جا به شناسهٔ خونه‌ای اشاره شده، همان‌جا هم عوض می‌شود
        pat = re.compile('(?<![۰-۹])(' + '|'.join(sorted(map(re.escape, mp), key=len, reverse=True)) + ')(?![\u0621-\u06cc\u200c])'); re_id = lambda t: pat.sub(lambda m: mp[m[1]], t)
        Q = json.loads(re_id(json.dumps(Q, ensure_ascii=False))); G['GUIDE.md'] = re_id(G['GUIDE.md']); G['hooks.json'] = re_id(G['hooks.json'])
        X['needs'] = {}
        for t in Q['topics']:
            for b in t.get('needs', []): bn, bl = en(b).split(); v = X['needs'].setdefault(t['n'], {}); v[bn] = max(v.get(bn, 0), LET.index(bl) + 1)
    if any(q.get('low') for q in Q['topics']): G['queue.json'] = json.dumps(Q, ensure_ascii=False, indent=1); pack(G, B(w, i) + '/guide.bin'); wj(B(w, i) + '/index.json', X)
    wj(B(w, i) + '/low.json', {'slots': sorted(built)})
    return f"غربال ثبت شد: {fa(len(built))} رمزِ ساخته‌شده کم‌سؤال است و {fa(sum(len(q.get('low', [])) for q in Q['topics']))} نکته بدون رمز می‌ماند"
def gsha(w, i): return hashlib.sha1(open(B(w, i) + '/guide.bin', 'rb').read()).hexdigest()
def seal(w, i, more=None):
    """قفل‌شده به خواستهٔ Salla (2026-12-25) برای همهٔ درس‌ها: نکته‌ای که خودش انتخاب نکرده رمز نمی‌گیرد. انتخاب‌ها داخل guide.bin (قفل) می‌مانند و ok.json فقط وقتی هست که همهٔ خونه‌های ساخته‌نشده انتخاب او باشند. بدون حرف خودش عوض نشود"""
    G = unpack(B(w, i) + '/guide.bin'); A = json.loads(G.get('ok.json', '{}')); Q = json.loads(G['queue.json'])
    if more: A.update(more); G['ok.json'] = json.dumps(A, ensure_ascii=False); pack(G, B(w, i) + '/guide.bin')
    miss = [(q, s) for q in Q['topics'] if not os.path.exists(T(w, i, q['n'], 'bin')) for s in q['slots'] if norm(s['q'] + s['text']) not in A]
    p = B(w, i) + '/ok.json'
    if miss: os.path.exists(p) and os.remove(p)
    else: wj(p, {'g': gsha(w, i)})
    return miss
def library(i):
    """مبحث تمام شد: کتاب رمز همین درس در کتابخونه تازه می‌شود. اگر نشد، رمزها در شاخهٔ ramz می‌مانند و با تمام شدن مبحث بعدی دوباره امتحان می‌شود"""
    w = tempfile.mkdtemp(); os.rmdir(w)
    try:  # همیشه با تازه‌ترین ابزار و قالبِ main ساخته می‌شود، نه با نسخه‌ای که این چت اول کار گرفته
        git('fetch', '-q', '--depth=1', 'origin', 'main'); git('worktree', 'add', '-q', '--no-checkout', '--detach', w, git('rev-parse', 'FETCH_HEAD').stdout.strip())
        git('checkout', '-q', 'HEAD', '--', 'tools', cwd=w)  # بدون sparse-checkout، چون worktreeهای بعدی آن را ارث می‌برند
        subprocess.run([sys.executable, w + '/tools/rambook.py', i], check=True)
    except (Exception, SystemExit) as e: print(f'کتاب کتابخونه تازه نشد ({e}). رمزها جای خودشان ثبت‌اند؛ یک بار دیگر بزن: python3 tools/ramz.py book {i}')
    finally: git('worktree', 'remove', '--force', w, check=False); shutil.rmtree(w, ignore_errors=True)
def mine(i):
    s = rj(f'{WORK}/{i}/.state')
    if not s: sys.exit('این چت هنوز مبحثی برنداشته (take)')
    return s['topic'], s['tok']
BATCH = 10   # یک منتقد حداکثر این تعداد رمز را با هم می‌بیند، تا سرسری رد نشود
def draft(i, D, only):
    """روش «منتقدِ آخر مبحث» (ایدهٔ Salla، 2026-12-25): سنجش همهٔ رمزهای مبحث پیش از نقد، و ساختن برگهٔ منتقد بدون کلید"""
    t, tok = mine(i); loc = f'{WORK}/{i}'; cache = loc + '/.cache'
    def f(w):
        c = claim(w, i, t)
        if c and c[1] != tok: sys.exit('این مبحث را چت دیگری برداشته. همین‌جا تمام کن.')
        open(T(w, i, t, 'claim'), 'w').write(f'{int(time.time())} {tok}'); return f'{i}: پیش‌نویس مبحث {t}'
    retry(f)
    with Tree() as w:
        G = unpack(B(w, i) + '/guide.bin', cache); q = [x for x in json.loads(G['queue.json'])['topics'] if x['n'] == t][0]; O = out(w, i, t, cache); C = cells(q, O)[len(O['slots']):]; R = registry(w, i, G, cache, skip=t)
    if [x.get('slot') for x in D] != [s['id'] for s in C]: sys.exit('فایل باید همهٔ خونه‌های ساخته‌نشدهٔ مبحث را به همین ترتیب داشته باشد: ' + '، '.join(s['id'] for s in C))
    bad, warn, W, M = [], [], {}, {}
    for x in D:
        z = (x.get('ramz') or '').strip(); no = x['slot']; st = x.get('state', 'ok')
        if st == 'none':
            if not x.get('note'): bad.append(f'{no}: برای «رمز نمی‌خواهد» دلیل را در note بنویس')
            continue
        if not z or not x.get('key'): bad.append(f'{no}: ramz و key لازم‌اند')
        if len(z.split()) > MAXW and not x.get('long'): bad.append(f'{no}: {len(z.split())} کلمه است و سقف {MAXW} است')
        bad += [f'{no}: {b}' for b in clash(x.get('hooks', []), R, x.get('same', []), x.get('near', []), sound=i in NEWHOOK)]
        for h in x.get('hooks', []): W.setdefault(norm(h['w']), {}).setdefault(norm(h['m']), (h['w'], h['m'], no)); M.setdefault(norm(h['m']), {}).setdefault(norm(h['w']), (h['w'], h['m'], no))
    for v in W.values():
        if len(v) > 1: warn.append('یک کلمه برای چند چیز: ' + '، '.join(f'{a} = {b} ({n})' for a, b, n in v.values()))
    for v in M.values():
        if len(v) > 1: warn.append('چند کلمه برای یک چیز: ' + '، '.join(f'{a} = {b} ({n})' for a, b, n in v.values()))
    if bad: sys.exit('اول این‌ها را درست کن، بعد دوباره draft بزن (برگهٔ منتقد ساخته نشد):\n- ' + '\n- '.join(bad + warn))
    byid = {s['id']: s for s in C}; ids = [x['slot'] for x in D if x.get('state', 'ok') != 'none']
    if set(only) - set(ids): sys.exit('این شناسه‌ها در فایل نیستند: ' + '، '.join(set(only) - set(ids)))
    if only: ids = [x for x in ids if x in only]
    n = 1 + max([int(m[1]) for p in glob.glob(loc + '/jury-*.md') if (m := re.match(r'jury-(\d+)', os.path.basename(p)))] or [0]) if only else 1
    if n == 1: [os.remove(p) for p in glob.glob(loc + '/jury-*.md')]
    if n > 3: sys.exit('دو دور بازبینی تمام شده. رمزهایی که هنوز رد می‌شوند با state برابر weak و دلیل منتقد در note ثبت می‌شوند تا خودِ Salla نظر بدهد.')
    k = -(-len(ids) // BATCH); size = -(-len(ids) // k) if k else 0; X = {x['slot']: x for x in D}
    with Tree() as w: ask = open(w + '/jury.md', encoding='utf8').read()
    if warn: print('هشدار (اگر عمدی نیست پیش از نقد درستش کن):\n- ' + '\n- '.join(warn))
    for b in range(k):
        part = ids[b * size:(b + 1) * size]; nm = f'jury-{n}' + ('' if k == 1 else 'abcd'[b])
        rz = '\n\n'.join(f"### {a}\nسؤال: {byid[a]['q']}\nرمز: «{X[a]['ramz'].strip('«»')}»" for a in part)
        rest = [f"- {s['slot']}. {s['q']} «{s['ramz']}»" for s in O['slots'] if s.get('ramz')] + [f"- {x['slot']}. {byid[x['slot']]['q']} «{x['ramz'].strip('«»')}»" for x in D if x.get('ramz') and x['slot'] not in part]
        open(f'{loc}/{nm}-text.md', 'w', encoding='utf8').write('# متن علمی هر رمز\n\n' + '\n'.join(f"- **{a}.** {byid[a]['text']}" + (f"\n  - ایرادی که نقد قبلی گرفته بود: {X[a]['tried'][-1]['why']}. ببین حل شده یا نه، و ایراد تازه‌ای آمده یا نه." if only and X[a].get('tried') else '') for a in part) + '\n')
        open(f'{loc}/{nm}.md', 'w', encoding='utf8').write(ask.replace('{TITLE}', q['title']).replace('{TEXT}', f'{loc}/{nm}-text.md').replace('{CRITIC}', f'{loc}/critic.md').replace('{RAMZ}', rz).replace('{REST}', '\n'.join(rest) or 'چیزی نیست.').replace('{N}', fa(len(part))))
        print(f'برگهٔ منتقد ({fa(len(part))} رمز): {loc}/{nm}.md')
    if not k: print('رمزی برای نقد نیست؛ putall بزن')
WSTATE, GRACE = WORK + '/watch.json', 240   # حافظهٔ نگهبان در همان چت؛ کارگرِ صدازده تا ۲۴۰ ثانیه فرصت دارد مبحث بردارد
WHELP = """دستور کار «نگهبان زنجیرهٔ رمز» (خواستهٔ Salla، ۲۰۲۶/۱۲/۲۵).
کار تو فقط این است: هر وقت یکی از ۱۰ جا خالی شد، یک کارگر اجرا کنی. خودت رمز نمی‌سازی و مبحث برنمی‌داری. Salla این را خودش خواسته و برای هر اجرا از او نپرس.

۱. اولِ هر نوبت (چه پیام Salla، چه پیام «ادامهٔ نگهبانی») بزن: python3 tools/ramz.py watch start
   - اگر نوشت DONE: بنویس «زنجیره تمام شد» و تمام کن. send_later نزن.
   - اگر نوشت STOPPED: هیچ کاری نکن و تمام کن. send_later نزن.
   - اگر نوشت OK: با send_later برای ۲۶ دقیقهٔ بعد به همین چت این پیام را بگذار: «ادامهٔ نگهبانی: python3 tools/ramz.py watch help را بزن و طبق همان ادامه بده.»
۲. بعد پشت سر هم بزن: python3 tools/ramz.py watch   (در Bash با timeout برابر 600000؛ خودش منتظر می‌ماند و یک خط می‌دهد)
   - RUN و چند شناسه: برای هر شناسه یک بار fire_trigger بزن (فقط trigger_id، بدون متن). بعد دوباره watch.
   - WAIT: خبری نیست. دوباره watch.
   - REST: این نوبت بس است. فقط بنویس «نگهبان سر جایش است» و نوبت را تمام کن؛ همان پیام ۲۶ دقیقه‌ای نوبت بعد را شروع می‌کند. send_later تازه نزن.
   - DONE: بنویس «زنجیره تمام شد» و تمام کن.
   - STUCK یا STOP: همان خط را برای Salla بنویس و تمام کن.
۳. قاعده‌ها:
   - بین قدم‌ها هیچ توضیحی ننویس؛ هر کلمه توکن است.
   - list_triggers نزن (خیلی بلند است). هیچ کار زمان‌بندی‌شده‌ای را روشن، خاموش، عوض یا حذف نکن و کار تازه نساز. فقط fire_trigger، فقط روی شناسه‌هایی که watch داده.
   - اگر fire_trigger رد شد یا خطا داد دورش نزن و راه دیگری امتحان نکن: بزن python3 tools/ramz.py watch fail و بعد دوباره watch. اگر fail نوشت STOP، دلیل را برای Salla بنویس و تمام کن.
   - اگر Salla نوشت «نگهبان بایست»: بزن python3 tools/ramz.py watch stop و تمام کن."""
def look():
    with Tree() as w:
        books = rj(w + '/chain.json', {'books': []})['books']; live = set(); fr = left = 0
        for i in books:
            X, S = state(w, i); live |= {f'{i}/{t}' for t, s in S.items() if s['live']}; fr += len(free(S)); left += sum(1 for s in S.values() if s['done'] < s['n'])
    return live, fr, left
def watch(a):
    """نگهبان: چیزی در شاخه نمی‌نویسد. منتظر می‌ماند تا جای خالی پیدا شود و شناسهٔ کارگرهایی را که باید اجرا شوند در یک خط می‌دهد."""
    sub = a[0] if a else ''
    if sub == 'help': return print(WHELP)
    st = rj(WSTATE, {}) or {}
    for k, v in dict(ids=[], idx=0, out=[], seen=[], start=0, budget=25, stop=False, fails=0, cool=0).items(): st.setdefault(k, v)
    save = lambda: wj(WSTATE, st)
    if sub == 'ids':
        ids = [x for x in a[1:] if re.fullmatch(r'trig_[A-Za-z0-9]+', x)]
        if not ids: sys.exit('شناسه‌ای داده نشد')
        st.update(ids=ids, idx=0, stop=False, fails=0, cool=0); save(); return print(f'{len(ids)} شناسه ذخیره شد')
    if sub == 'stop': st['stop'] = True; save(); return print('STOPPED')
    if sub == 'fail':   # fire_trigger اجرا نشد: جاها پس داده می‌شوند و نگهبان ۵ دقیقه دست نگه می‌دارد
        st['out'] = []; st['fails'] += 1; st['cool'] = time.time() + 300; save()
        return print('STOP: سه بار پشت هم اجرا نشد' if st['fails'] >= 3 else 'OK')
    if not st['ids']: sys.exit('اول شناسهٔ کارگرها را بده: watch ids trig_… trig_…')
    if st['stop']: return print('STOPPED')
    if sub == 'start':
        st['start'] = time.time(); st['budget'] = int(en(a[1])) if a[1:] else 25; save()
        return print('OK' if look()[2] else 'DONE')
    maxs = int(en(sub)) if sub else 540; t0 = time.time()
    if not st['start']: st['start'] = t0
    while True:
        try: live, fr, left = look()
        except RuntimeError: time.sleep(20); continue
        now = time.time(); new = live - set(st['seen']); st['seen'] = sorted(live)
        if new: st['fails'] = 0
        st['out'] = sorted(x for x in st['out'] if now - x < GRACE)[len(new):]   # هر مبحثِ تازه‌برداشته‌شده یکی از صدازده‌ها را تسویه می‌کند
        if not left: save(); return print('DONE')
        n = min(CRIT - len(live), fr) - len(st['out']) if now >= st['cool'] else 0
        if n > 0:
            ids = [st['ids'][(st['idx'] + k) % len(st['ids'])] for k in range(n)]
            st['idx'] = (st['idx'] + n) % len(st['ids']); st['out'] += [now] * n; save(); return print('RUN ' + ' '.join(ids))
        save()
        if not fr and not live and not st['out']: return print('STUCK: مبحث مانده ولی هیچ‌کدام آزاد نیست؛ python3 tools/ramz.py status ID را ببین')
        if now - st['start'] > st['budget'] * 60: return print('REST')
        if now - t0 > maxs: return print('WAIT')
        time.sleep(20)
def chain(a):
    sub, ids = a[0], a[1:]
    if sub in ('add', 'rm') and ids:
        def f(w):
            c = rj(w + '/chain.json', {'books': []}); old = list(c['books'])
            for i in ids:
                if sub == 'add' and not os.path.exists(B(w, i) + '/low.json'): sys.exit(f'نکته‌های کتاب {i} هنوز بازبینی نشده. طبق tools/triage.md فهرست پیشنهادی حذف و اضافه را به Salla نشان بده و بعد از تأیید او با «low {i} FILE.json» ثبت کن (اگر چیزی حذف نشد، فهرست خالی [])، بعد دوباره chain add بزن.')
                if sub == 'add' and (rj(B(w, i) + '/ok.json') or {}).get('g') != gsha(w, i): sys.exit(f'در صف {i} نکته‌هایی هست که Salla ندیده یا انتخاب نکرده. خواستهٔ او (2026-12-25): فقط نکته‌ای که خودش انتخاب کرده رمز می‌گیرد. «approve {i}» آن‌ها را نشان می‌دهد؛ طبق tools/triage.md بند ۷ صفحه بساز، بعد از جواب او ثبت کن و دوباره chain add بزن. این شرط را دور نزن.')
                if sub == 'add': index(w, i); c['books'] = [b for b in c['books'] if b != i] + [i]
                else: c['books'] = [] if i == 'all' else [b for b in c['books'] if b != i]
            if c['books'] == old: return None
            wj(w + '/chain.json', c); return f'زنجیره: {sub} ' + ' '.join(ids)
        retry(f); print('زنجیره:', 'اضافه شد' if sub == 'add' else 'برداشته شد', *ids)
    elif sub in ('list', 'next'):
        R = []; CL = [0, 0]
        def f(w):
            c = rj(w + '/chain.json', {'books': []}); R.clear(); fin = []; CL[0] = rj(w + '/critic.json', {'left': 10**6}).get('left', 0); CL[1] = 0
            for i in c['books']:
                X, S = state(w, i); CL[1] += sum(1 for t, x in S.items() if x['live'] and os.path.exists(T(w, i, t, 'mode'))); d = sum(s['done'] for s in S.values()); n = sum(s['n'] for s in S.values()); R.append(dict(id=i, title=X.get('title', i), done=d, n=n, free=len(free(S)), live=sum(s['live'] for s in S.values())))
                if d >= n: fin.append(i)
            if not fin: return None
            c['books'] = [b for b in c['books'] if b not in fin]; wj(w + '/chain.json', c); return 'زنجیره: کامل شد ' + ' '.join(fin)
        retry(f)
        for r in R: print(f"{r['id']} ({r['title']}): {fa(r['done'])} خونه از {fa(r['n'])} ساخته شده" + ('، کامل شد و از زنجیره برداشته شد' if r['done'] >= r['n'] else f"، {fa(r['free'])} مبحث آزاد، {fa(r['live'])} چت در حال کار"))
        R = [r for r in R if r['done'] < r['n']]
        if not R: print('زنجیره خالی است')
        elif sub == 'next':
            c = [r for r in R if r['free']] if (CL[1] < CRIT if CL[0] > 0 else sum(r['live'] for r in R) < LIVE) else []   # مبحثِ روش منتقد «بعدی» نمی‌خواهد؛ سقف خودش را دارد
            print('کتاب بعدی: ' + min(c, key=lambda r: (r['live'], random.random()))['id'] if c else 'الان مبحث آزاد نیست')
    else: sys.exit(__doc__)
def main(a):
    if not a: sys.exit(__doc__)
    if a[0] == 'chain': return chain(a[1:] or ['list'])
    if a[0] == 'watch': return watch(a[1:])
    if a[0] in ('howto', 'prompt'):
        with Tree() as w: s = open(f"{w}/{({'critic': 'howto-critic.md', 'end': 'howto-end.md'}.get(''.join(a[1:]), 'howto.md')) if a[0] == 'howto' else 'prompt.txt'}", encoding='utf8').read()
        return print(s.replace('{N}', fa(en(a[1]))) if a[0] == 'prompt' else s)
    if a[0] == 'init':
        d = tempfile.mkdtemp(); r = git('fetch', '-q', '--depth=1', 'origin', BR, check=False)
        if r.returncode:  # شاخه هنوز نیست: یک شاخهٔ خالی و جدا از main ساخته می‌شود
            git('worktree', 'add', '-q', '--detach', d + '/w', 'HEAD'); w = d + '/w'; git('checkout', '-q', '--orphan', 'ramz-' + secrets.token_hex(3), cwd=w); git('rm', '-rfq', '.', cwd=w)
            [shutil.copy(f'{a[1]}/{x}', w) for x in ('howto.md', 'prompt.txt')]; wj(w + '/chain.json', {'books': []}); ok = push(w, 'زنجیرهٔ رمز: شروع'); git('worktree', 'remove', '--force', w, check=False)
            return print('شاخهٔ ramz ساخته شد' if ok else 'نشد')
        def f(w): [shutil.copy(f'{a[1]}/{x}', w) for x in ('howto.md', 'prompt.txt', 'howto-critic.md', 'howto-end.md', 'jury.md') if os.path.exists(f'{a[1]}/{x}')]; return 'زنجیرهٔ رمز: دستور کار'
        retry(f); return print('دستور کار به‌روز شد')
    if len(a) < 2: sys.exit(__doc__)
    if a[0] == 'critic':
        k = int(en(a[1]))
        def f(w): wj(w + '/critic.json', {'left': k}); return f'روش منتقد: {k} مبحث'
        retry(f); return print(f'{fa(k)} مبحثِ بعدی با روش «منتقدِ جدا» ساخته می‌شوند')
    if a[0] == 'relay':   # relay N ok|no : ثبت این‌که چتِ کارگر N توانست چت بعدی را صدا بزند یا نه (relay log برای دیدن)
        if a[1] == 'log':
            with Tree() as w: return print(open(w + '/relay.log', encoding='utf8').read() if os.path.exists(w + '/relay.log') else 'هنوز چیزی ثبت نشده')
        line = f"{time.strftime('%m-%d %H:%M', time.gmtime())} {en(a[1])} {' '.join(a[2:])[:80]}\n"
        def f(w):
            L = (open(w + '/relay.log', encoding='utf8').readlines() if os.path.exists(w + '/relay.log') else [])[-300:] + [line]
            open(w + '/relay.log', 'w', encoding='utf8').write(''.join(L)); return 'زنجیرهٔ رمز: صدا زدن چت بعدی'
        retry(f); return print('ثبت شد')
    cmd, i, rest = a[0], a[1], a[2:]
    if cmd == 'status':
        with Tree() as w: X, S = state(w, i)
        for t in X['order']:
            s = S[t]; print(f"{fa(t):>4}  {fa(s['done'])}/{fa(s['n'])}  " + ('تمام' if s['done'] >= s['n'] else 'در دست کار' if s['live'] else 'منتظر پایه' if s['blocked'] else 'نیمه‌کاره، آزاد' if s['done'] else 'آزاد'))
        print(f"جمع: {fa(sum(s['done'] for s in S.values()))} خونه از {fa(sum(s['n'] for s in S.values()))}")
    elif cmd in ('new', 'guide'):
        pin(); src = rest[0]; Q = rj(src + '/queue.json'); L = LET
        X = dict(title=Q['title'], order=[t['n'] for t in Q['topics']], n={t['n']: len(t['slots']) for t in Q['topics']}, needs={})
        for t in Q['topics']:
            assert [s['id'] for s in t['slots']] == [f"{fa(t['n'])} {L[k]}" for k in range(len(t['slots']))], t['n']
            for b in t.get('needs', []):
                bn, bl = en(b).split(); assert bn in X['n'] and bn != t['n'], b; X['needs'].setdefault(t['n'], {}); X['needs'][t['n']][bn] = max(X['needs'][t['n']].get(bn, 0), L.index(bl) + 1)
        def f(w):
            if cmd == 'new': assert not os.path.exists(B(w, i)), 'این کتاب از قبل هست'
            X['pn'] = {t: k for t, k in (rj(B(w, i) + '/index.json') or {}).get('pn', {}).items() if t in X['n']}   # نقشهٔ کارگرها با عوض شدن صف از دست نمی‌رود
            for t, k in X['pn'].items():
                X['n'][t] = k
                for v in X['needs'].values(): v.update({t: k} if t in v else {})
            for t in X['order']: assert dn(w, i, t) <= X['n'][t], f'مبحث {t} بیشتر از صف تازه خونهٔ ساخته‌شده دارد'
            os.makedirs(B(w, i) + '/t', exist_ok=True); keep = {k: v for k, v in unpack(B(w, i) + '/guide.bin').items() if k not in ('queue.json', 'GUIDE.md', 'hooks.json')} if os.path.exists(B(w, i) + '/guide.bin') else {}; pack({**{x: open(f'{src}/{x}', encoding='utf8').read() for x in ('queue.json', 'GUIDE.md', 'hooks.json')}, **keep}, B(w, i) + '/guide.bin'); wj(B(w, i) + '/index.json', X); seal(w, i); return f'{i}: صف و دستور کار'
        retry(f); print(f"ذخیره شد: {fa(len(X['order']))} مبحث، {fa(sum(X['n'].values()))} خونه")
    elif cmd == 'take':
        pin(); tok = secrets.token_hex(6); got = []
        def f(w):
            X, S = state(w, i); got.clear()
            if rest:
                t = en(rest[0])
                if t not in S: sys.exit(f'مبحث {t} وجود ندارد')
                if S[t]['done'] >= S[t]['n']: sys.exit(f'مبحث {t} تمام شده')
                if S[t]['live']: sys.exit(f'مبحث {t} الان در چت دیگری در دست کار است')
                if S[t]['blocked']: sys.exit(f'مبحث {t} منتظر رمزهای پایه است')
            else:
                fr = free(S)
                if not fr: sys.exit('الان مبحث آزاد نیست')
                pri = [x for x in (rj(B(w, i) + '/first.json', []) or []) if x in fr]   # مبحث‌هایی که Salla خواسته اول ساخته شوند (first)
                t = pri[0] if pri else fr[0] if S[fr[0]]['done'] or S[fr[0]]['base'] else random.choice(fr[:6])  # نیمه‌کاره اول؛ بین آزادها شانسی، تا چت‌های هم‌زمان کمتر به هم بخورند
            got.append(t); os.makedirs(B(w, i) + '/t', exist_ok=True); open(T(w, i, t, 'claim'), 'w').write(f'{int(time.time())} {tok}')
            cj = rj(w + '/critic.json', {'left': 10**6})
            if mode(w, i, t): got.append(mode(w, i, t))
            elif cj.get('left', 0) > 0 and not S[t]['done']:   # فقط مبحثِ دست‌نخورده، تا دو روش در یک مبحث قاطی نشوند
                cj['left'] -= 1; wj(w + '/critic.json', cj); open(T(w, i, t, 'mode'), 'w').write('critic'); got.append('critic')
            return f'{i}: رزرو مبحث {t}'
        retry(f)
        with Tree() as w: view(w, i, got[0], tok)
        if 'end' in got[1:]: return print('\nروش این مبحث «منتقدِ آخر مبحث» است (آزمایش). حالا فقط این را بزن و دقیقاً طبق آن پیش برو (دستور کار کامل همین است؛ howto بدون end را نخوان):\npython3 tools/ramz.py howto end')
        print('\nروش این مبحث «منتقدِ جدا» است. حالا فقط این را بزن و دقیقاً طبق آن پیش برو (دستور کار کامل همین است؛ howto بدون critic را نخوان):\npython3 tools/ramz.py howto critic' if 'critic' in got[1:] else '\nروش این مبحث «بعدی» است. حالا این را بزن و از قدم ۲ «پیام اول» پیش برو (take زده شده):\npython3 tools/ramz.py howto')
    elif cmd == 'next':
        pin(); t, tok = mine(i)
        with Tree() as w:
            c = claim(w, i, t)
            if c and c[1] != tok: sys.exit('این مبحث را چت دیگری برداشته؛ همین‌جا تمام کن')
            view(w, i, t, tok)
    elif cmd == 'plan':
        pin(); t, tok = mine(i); P = rj(rest[0]); cache = f'{WORK}/{i}/.cache'
        if not P or not all(x.get('from') and x.get('q') and x.get('text') and x.get('tag') for x in P): sys.exit('هر خونه from و q و text و tag می‌خواهد')
        def f(w):
            c = claim(w, i, t)
            if c and c[1] != tok: sys.exit('این مبحث را چت دیگری برداشته. همین‌جا تمام کن.')
            G = unpack(B(w, i) + '/guide.bin', cache); q = [x for x in json.loads(G['queue.json'])['topics'] if x['n'] == t][0]; O = out(w, i, t, cache); k = len(O['slots']); cur = cells(q, O); left = {s['id']: s for s in cur[k:]}
            used = {b for x in P for b in x['from']}
            if used - set(left): sys.exit('این خونه‌ها ساخته شده‌اند یا وجود ندارند: ' + '، '.join(sorted(used - set(left))))
            if set(left) - used: sys.exit('این خونه‌ها جا مانده‌اند و هیچ نکته‌ای نباید بی‌خبر حذف شود: ' + '، '.join(x for x in left if x not in used) + '\nاگر رمز نمی‌خواهند هم در نقشه بمانند و با state برابر none ثبت شوند.')
            if k + len(P) > len(LET): sys.exit('تعداد خونه‌ها زیاد است')
            new = []
            for j, x in enumerate(P):
                was = [y for b in x['from'] for y in (left[b].get('was') or [left[b]['q']])]; s = dict(id=f'{fa(t)} {LET[k + j]}', q=x['q'], text=x['text'], tag=x['tag'])
                if was != [x['q']]: s['was'] = list(dict.fromkeys(was))
                if x.get('maybe'): s['maybe'] = True
                new.append(s)
            O['plan'] = cur[:k] + new; pack({'out.json': json.dumps(O, ensure_ascii=False, indent=1)}, T(w, i, t, 'bin')); os.path.exists(T(w, i, t, 'n')) or open(T(w, i, t, 'n'), 'w').write(str(k))
            X = index(w, i); m = len(O['plan']); X['n'][t] = m; X.setdefault('pn', {})[t] = m
            for v in X.get('needs', {}).values():
                if t in v: v[t] = m   # مبحثی که منتظر این پایه است تا آخرِ نقشهٔ تازه صبر می‌کند
            wj(B(w, i) + '/index.json', X); open(T(w, i, t, 'claim'), 'w').write(f'{int(time.time())} {tok}'); return f'{i}: نقشهٔ مبحث {t}'
        retry(f); print('نقشهٔ مبحث عوض شد')
        with Tree() as w: view(w, i, t, tok)
    elif cmd == 'put':
        pin(); t, tok = mine(i); P = rj(rest[0]); st = P.get('state', 'ok'); rz = (P.get('ramz') or '').strip(); cache = f'{WORK}/{i}/.cache'
        if st not in ('ok', 'weak', 'none'): sys.exit('state باید ok یا weak یا none باشد')
        if st == 'none':
            if not P.get('note'): sys.exit('برای «رمز نمی‌خواهد» دلیل را در note بنویس')
        else:
            if not rz or not P.get('key'): sys.exit('ramz و key لازم‌اند')
            nw = len(rz.split())
            if nw > MAXW and not P.get('long'): sys.exit(f'رمز {nw} کلمه است و سقف {MAXW} است. یعنی هنوز دو نکته با هم آمده‌اند؛ کوتاهش کن. فقط اگر واقعاً یک تصویرِ ساده است، دلیلش را در "long" بنویس.')
            if st == 'weak' and not P.get('note'): sys.exit('برای رمز ضعیف، جای ضعف را در note بنویس')
        def f(w):
            c = claim(w, i, t)
            if c and c[1] != tok: sys.exit('این مبحث را چت دیگری برداشته؛ این خونه ثبت نشد. همین‌جا تمام کن.')
            G = unpack(B(w, i) + '/guide.bin', cache); q = [x for x in json.loads(G['queue.json'])['topics'] if x['n'] == t][0]; O = out(w, i, t, cache); k = len(O['slots']); C = cells(q, O)
            if k >= len(C): sys.exit('این مبحث تمام شده')
            if P.get('slot') != C[k]['id']: sys.exit(f"نوبت خونهٔ {C[k]['id']} است، نه {P.get('slot')}")
            R = registry(w, i, G, cache, skip=t); bad = clash(P.get('hooks', []), R, P.get('same', []), P.get('near', []), sound=i in NEWHOOK)
            if bad: sys.exit('برخورد قلاب:\n- ' + '\n- '.join(bad) + '\nاگر واقعاً همان معنی است، کلمه را در "same" بنویس. اگر فقط صدای یک قلاب ثابت را دارد: وقتی کلِ عبارت خودش اسمِ چیزِ تازه را می‌دهد (مثل «سفت تا زدیم» برای سفتازیدیم) کلمه را در "near" بنویس؛ وقتی فقط همان صدای قلاب ثابت است (مثل «تا کسی» کنار «تاکسی») قلاب دیگری بساز.')
            O['slots'].append(dict(slot=P['slot'], q=C[k]['q'], text=C[k]['text'], ramz=rz, key=P.get('key', ''), hooks=P.get('hooks', []), state=st, note=P.get('note', ''), at=int(time.time()), **({'tried': P['tried']} if P.get('tried') else {})))
            pack({'out.json': json.dumps(O, ensure_ascii=False, indent=1)}, T(w, i, t, 'bin')); open(T(w, i, t, 'n'), 'w').write(str(k + 1))
            if k + 1 >= len(C): os.path.exists(T(w, i, t, 'claim')) and os.remove(T(w, i, t, 'claim'))
            else: open(T(w, i, t, 'claim'), 'w').write(f'{int(time.time())} {tok}')
            return f"{i}: خونهٔ {P['slot']}"
        retry(f); print('ثبت شد:', P['slot'])
        with Tree() as w: left = view(w, i, t, tok)
        if not left: library(i)
    elif cmd == 'endcritic':
        ts = [en(x) for x in rest]
        def f(w):
            X, S = state(w, i); bad = [t for t in ts if t not in S or S[t]['done'] or S[t]['live'] or S[t]['blocked'] or os.path.exists(T(w, i, t, 'bin'))]
            if bad or not ts: sys.exit('این مبحث‌ها دست‌نخورده و آزاد نیستند: ' + '، '.join(bad))
            for t in ts: os.makedirs(B(w, i) + '/t', exist_ok=True); open(T(w, i, t, 'mode'), 'w').write('end')
            wj(B(w, i) + '/first.json', ts); return f'{i}: آزمایش منتقد آخر مبحث'
        retry(f); print('با منتقدِ آخر مبحث و اول از همه: ' + '، '.join(map(fa, ts)))
    elif cmd == 'draft': pin(); draft(i, rj(rest[0]), rest[1:])
    elif cmd == 'putall':
        pin(); t, tok = mine(i); L = rj(rest[0])
        with Tree() as w: have = {s['slot'] for s in out(w, i, t)['slots']}
        b = io.StringIO()
        for P in L:
            if P['slot'] in have: continue
            p = f'{WORK}/{i}/.put.json'; wj(p, P); b = io.StringIO()
            try:
                with contextlib.redirect_stdout(b): main(['put', i, p])
            except SystemExit as e: sys.exit(f"{P['slot']} ثبت نشد: {e}\nقبلی‌ها ثبت شدند. همین را درست کن و دوباره putall بزن؛ ثبت‌شده‌ها رد می‌شوند.")
            print('ثبت شد:', P['slot'])
        print(b.getvalue().strip().split('\n', 1)[-1] if L else '')
    elif cmd == 'use':
        if not rest:
            with Tree() as w: return [print(os.path.basename(p)[:-4], open(p, encoding='utf8').read()) for p in sorted(glob.glob(B(w, i) + '/t/*.use'))] and None
        t = mine(i)[0]; u = json.loads(rest[0])
        def f(w): wj(T(w, i, t, 'use'), dict(u, mode=mode(w, i, t), slots=dn(w, i, t))); return f'{i}: مصرف مبحث {t}'
        retry(f); print('ثبت شد')
    elif cmd == 'fix':   # بازسازی رمزِ ردشده (خواستهٔ Salla، 2026-12-25): فقط همان خونه عوض می‌شود و رمز قبلی با دلیلش در old می‌ماند
        pin(); P = rj(rest[0]); rz = (P.get('ramz') or '').strip(); t = en(P['slot'].split()[0])
        if not rz or not P.get('key') or not P.get('why'): sys.exit('ramz، key و why (دلیل رد قبلی) لازم‌اند')
        if len(rz.split()) > MAXW and not P.get('long'): sys.exit(f'رمز {len(rz.split())} کلمه است و سقف {MAXW} است')
        def f(w):
            if not os.path.exists(T(w, i, t, 'bin')): sys.exit(f'مبحث {t} هنوز ساخته نشده')
            G = unpack(B(w, i) + '/guide.bin'); O = out(w, i, t); S = [x for x in O['slots'] if x['slot'] == P['slot']]
            if not S: sys.exit('این خونه ثبت نشده: ' + P['slot'])
            R = registry(w, i, G, None, skip=t) + [dict(h, src=x['slot']) for x in O['slots'] if x['slot'] != P['slot'] for h in x.get('hooks', [])]
            bad = clash(P.get('hooks', []), R, P.get('same', []), P.get('near', []), sound=i in NEWHOOK)
            if bad: sys.exit('برخورد قلاب:\n- ' + '\n- '.join(bad))
            x = S[0]; x.setdefault('old', []).append(dict(ramz=x.get('ramz', ''), key=x.get('key', ''), at=x.get('at'), why=P['why']))
            x.update(ramz=rz, key=P['key'], hooks=P.get('hooks', []), note=P.get('note', ''), state='ok', at=int(time.time()))
            pack({'out.json': json.dumps(O, ensure_ascii=False, indent=1)}, T(w, i, t, 'bin')); return f"{i}: بازسازی خونهٔ {P['slot']}"
        retry(f); print('عوض شد:', P['slot'])
        if '--nobook' not in rest: library(i)
    elif cmd == 'book': pin(); library(i)
    elif cmd == 'add':
        pin(); P = rj(rest[0]); said = []
        def f(w):
            G = unpack(B(w, i) + '/guide.bin'); Q = json.loads(G['queue.json']); X = index(w, i); said.clear()
            nz = lambda t: norm(t).rstrip('.'); old = {nz(s['text']): s['id'] for q in Q['topics'] for s in cells(q, out(w, i, q['n']))}; tags = {s['tag'] for q in Q['topics'] for s in q['slots']}; groups = {q.get('group', '') for q in Q['topics']}
            for q in P:
                n = str(max(int(t['n']) for t in Q['topics']) + 1); assert q['title'] and q['slots'] and len(q['slots']) <= len(LET), q.get('title')
                S = [dict(id=f'{fa(n)} {LET[k]}', q=s['q'], text=s['text'], tag=s['tag'], maybe=bool(s.get('maybe')), **({'src': s['src']} if s.get('src') else {})) for k, s in enumerate(q['slots'])]
                dup = [f"{s['text']} (= {old[nz(s['text'])]})" for s in S if nz(s['text']) in old]
                if dup: sys.exit('این نکته‌ها از قبل در صف‌اند: ' + '، '.join(dup))
                bad = [s['tag'] for s in S if s['tag'] not in tags]
                if bad: sys.exit('شاخهٔ ناشناخته: ' + '، '.join(bad) + '. شاخه‌های این کتاب: ' + '، '.join(sorted(tags)))
                if q.get('group', '') not in groups: said.append(f"بخش تازه: {q.get('group', '')}"); groups.add(q.get('group', ''))
                old.update({nz(s['text']): s['id'] for s in S}); Q['topics'].append(dict(n=n, title=q['title'], group=q.get('group', ''), notes=q.get('notes', []), slots=S, needs=q.get('needs', []))); X['order'].append(n); X['n'][n] = len(S)
                for b in q.get('needs', []):
                    bn, bl = en(b).split(); assert bn in X['n'] and bn != n, b; v = X['needs'].setdefault(n, {}); v[bn] = max(v.get(bn, 0), LET.index(bl) + 1)
                said.append(f"{fa(n)}. {q['title']} ({fa(len(S))} خونه)")
            G['queue.json'] = json.dumps(Q, ensure_ascii=False, indent=1); pack(G, B(w, i) + '/guide.bin'); wj(B(w, i) + '/index.json', X); seal(w, i); return f'{i}: {len(P)} مبحث تازه در صف'
        retry(f); print('به صف اضافه شد:\n' + '\n'.join(said))
    elif cmd == 'low':
        pin(); ids = rj(rest[0]); said = []
        def f(w): said[:] = [triage(w, i, ids)]; seal(w, i); return f'{i}: غربال نکته‌های کم‌سؤال'
        retry(f); print(said[0])
    elif cmd == 'approve':
        pin(); k1 = lambda x: re.sub(r'\s+', ' ', en(x).replace('\u200c', '')).strip(); said = []
        K = rj(rest[0]) if rest and os.path.exists(rest[0]) else None
        if K is None:
            if len(rest) > 1: sys.exit('فایل KEPT پیدا نشد: ' + rest[0])
            with Tree() as w: miss = seal(w, i)
        else:
            if not isinstance(K, list) or not all(isinstance(r, dict) and r.get('id') and r.get('text') for r in K): sys.exit('KEPT باید فهرست موردهای ✓ باشد: [{"id","q","text"}]')
            ids = {k1(r['id']) for r in K}; txt = {norm(r.get('q', '') + r['text']): r['id'] for r in K if r.get('q')}; M = {k1(a): b for a, b in (rj(rest[1]) if len(rest) > 1 else {}).items()}
            def f(w):
                Q = json.loads(unpack(B(w, i) + '/guide.bin')['queue.json']); S = {k1(s['id']): s for q in Q['topics'] for s in q['slots']}; new = {}
                if set(M) - set(S): sys.exit('این خونه‌ها در صف نیستند: ' + '، '.join(sorted(set(M) - set(S))))
                for a, s in S.items():
                    n = norm(s['q'] + s['text']); src = M.get(a) or s.get('src'); L = src if isinstance(src, list) else [src] if src else []
                    if n in txt: new[n] = txt[n]
                    elif L and all(k1(x) in ids for x in L): new[n] = '، '.join(L)
                    elif a in M: sys.exit(f"خونهٔ {s['id']} به {src} وصل شده، ولی او {src} را انتخاب نکرده")
                said[:] = [len(new)]; miss[:] = seal(w, i, new); return f'{i}: ثبت انتخاب‌های Salla'
            miss = []; retry(f); print(f'{fa(said[0])} خونه به انتخاب خودِ او وصل شد')
        if not miss: return print('همهٔ خونه‌های ساخته‌نشدهٔ این صف انتخاب خودِ اوست؛ chain add مانعی ندارد')
        for q in dict.fromkeys(q['n'] for q, _ in miss): t = [(a, s) for a, s in miss if a['n'] == q]; print(f"{fa(q):>4}  {t[0][0]['title']}: " + '، '.join(s['id'].split()[-1] for _, s in t))
        print(f'{fa(len(miss))} خونه هنوز انتخاب او نیست و رمز نمی‌گیرد')
        if K is None and rest:
            g = lambda q: q.get('group') or 'بقیه'; G = list(dict.fromkeys(g(q) for q, _ in miss))
            wj(rest[0], dict(title='', label='', key='', base=0, secs=[[f's{k}', x, ''] for k, x in enumerate(G)], items=[dict(id=en(s['id']), sec=f's{G.index(g(q))}', group=g(q), topic=q['title'], q=s['q'], text=s['text'], note='', src='', pre=0 if s.get('maybe') else 1) for q, s in miss]))
            print('فهرست برای choose.py نوشته شد؛ title، label و key را پر کن:', rest[0])
    elif cmd == 'release':
        t, tok = mine(i)
        def f(w):
            c = claim(w, i, t)
            if not c or c[1] != tok: return None
            os.remove(T(w, i, t, 'claim')); return f'{i}: آزاد کردن مبحث {t}'
        retry(f); print('مبحث آزاد شد')
    elif cmd == 'first':
        ts = [en(x) for x in rest]
        def f(w):
            X, S = state(w, i); bad = [t for t in ts if t not in S or S[t]['done'] >= S[t]['n'] or S[t]['live']]
            if bad: sys.exit('این مبحث‌ها نیستند، تمام شده‌اند یا در دست کارند: ' + '، '.join(bad))
            wj(B(w, i) + '/first.json', ts); return f'{i}: مبحث‌های اول'
        retry(f); print('فهرست خالی شد' if not ts else 'کارگرهای بعدی اول این‌ها را برمی‌دارند: ' + '، '.join(fa(t) for t in ts))
    elif cmd == 'hook':
        pin(); st = rj(f'{WORK}/{i}/.state', {}) or {}
        cache = f'{WORK}/{i}/.cache' if os.path.isdir(f'{WORK}/{i}/.cache') else None
        with Tree() as w: R = registry(w, i, unpack(B(w, i) + '/guide.bin', cache), cache, skip=st.get('topic'))
        for x in rest:
            hit = sorted({f"«{r['m']}» ({r['src']})" for r in R if norm(r['w']) == norm(x)}); nr = sorted({f"«{r['w']}» = {r['m']}" for r in R if r['src'] == 'ثابت' and norm(r['w']) in grams(x) and norm(r['w']) != norm(x)})
            print(f"{x}: " + ('آزاد است' if not hit and not nr else '؛ '.join((['خرج شده برای ' + '، '.join(hit)] if hit else []) + (['صدای قلاب ثابتِ ' + '، '.join(nr) + ' را دارد'] if nr else []))))
    elif cmd == 'lesson':
        pin(); txt = open(rest[0], encoding='utf8').read().strip(); H = '## درس‌های تازه (از تست و مرور)'
        if not txt: sys.exit('فایل خالی است')
        def f(w):
            G = unpack(B(w, i) + '/guide.bin'); g = G['GUIDE.md'].rstrip() + ('' if H in G['GUIDE.md'] else '\n\n' + H + '\n') + '\n' + txt + '\n'; G['GUIDE.md'] = g
            pack(G, B(w, i) + '/guide.bin'); seal(w, i); return f'{i}: درس تازه'
        retry(f); print('به دستور کار کتاب اضافه شد')
    elif cmd == 'collect':
        pin(); L = []
        with Tree() as w:
            G = unpack(B(w, i) + '/guide.bin'); Q = json.loads(G['queue.json']); L.append(f"# {Q['title']}\n")
            for q in Q['topics']:
                O = out(w, i, q['n']); ob = {s['slot']: s for s in O['slots']}; L.append(f"\n## {fa(q['n'])}. {q['title']}\n")
                for s in cells(q, O):
                    b = ob.get(s['id']); L.append(f"### {s['id']}. {s['q']}" + ('' if b else ' — ساخته نشده') + (' — ضعیف' if b and b['state'] == 'weak' else ''))
                    L.append(f"- متن: {s['text']}")
                    if b: L += [f"> {b['ramz']}" if b.get('ramz') else '- رمز نمی‌خواهد.', f"- کلید: {b['key']}" if b.get('key') else '', f"- یادداشت: {b['note']}" if b.get('note') else '']
                    L.append('')
        open(rest[0], 'w', encoding='utf8').write('\n'.join(x for x in L if x is not None)); print('نوشته شد:', rest[0])
    else: sys.exit(__doc__)
if __name__ == '__main__': main(sys.argv[1:])
