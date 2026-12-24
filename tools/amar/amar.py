#!/usr/bin/env python3
"""کار چند چت هم‌زمان روی کتاب «آمار پزشکی» (از کانال آمار دکتر پورماجد). هر فصل فایل قفل‌دار خودش را دارد: refs/amar-book/ch/NN.bin
رمز شخصی از REF_PIN و رمز عمومی از PUB_PIN خوانده می‌شود (هر دو در حافظه‌اند؛ کتاب با رمز عمومی باز می‌شود تا مهران هم ببیند).
  status            فصل‌های آماده، در دست کار و آزاد
  start N | next    فصل را رزرو می‌کند و پوشهٔ کار را در /home/claude/amar-work می‌سازد (راهنما، نقشهٔ فصل‌ها، متن وایس‌ها، عکس‌های کانال، فصل‌های آماده)
  shot N            ساخت محلی و عکس گوشی از سرفصل، وسط و جمع‌بندی فصل (‎/home/claude/amar-work/shot-*.jpg)
  publish N         فصل را قفل می‌کند، کل کتاب را از همهٔ فصل‌های آماده روی تازه‌ترین main می‌سازد و در کتابخونه می‌گذارد؛ وقتی هر ۱۱ فصل هست نسخهٔ قفسهٔ جمع‌بندی (amar-sum) را هم تازه می‌کند
  mat N             مواد خام فصل N به ترتیب کانال در یک فایل (mat-NN.txt)
  release N         پس دادن فصل رزروشده
"""
import glob, json, os, re, shutil, subprocess, sys, tempfile, time
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W = '/home/claude/amar-work'
R = 'refs/amar-book'
NCH = 11
META = {'id': 'amar', 'title': 'آمار پزشکی', 'shelf': 'درسنامه و تست', 'color': '#232a63', 'icon': 'chart', 'path': 'amar.html'}
STALE = 8 * 3600
fa = lambda s: str(s).translate(str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹'))
PY = sys.executable


def git(*c, check=True):
    r = subprocess.run(['git', *c], cwd=ROOT, capture_output=True, text=True)
    if check and r.returncode: raise RuntimeError(' '.join(c[:3]) + ': ' + r.stderr[-500:])
    return r


def sync():
    for i in range(5):
        if not git('fetch', '-q', '--depth=1', 'origin', 'main', check=False).returncode: break
        time.sleep(4)
    git('reset', '-q', '--hard', 'FETCH_HEAD')


def ref(*a): subprocess.run([PY, os.path.join(ROOT, 'tools/ref.py'), *a], check=True, cwd=ROOT)
def done(): return sorted(int(os.path.basename(f)[:2]) for f in glob.glob(os.path.join(ROOT, R, 'ch', '*.bin')))
def claims():
    o = {}
    for f in glob.glob(os.path.join(ROOT, R, 'claim', '*')):
        t = float(open(f).read().strip() or 0)
        if time.time() - t < STALE: o[int(os.path.basename(f))] = t
    return o


def push(msg):
    git('add', '-A', R, 'books', 'books.json', 'exams')
    if not git('status', '--porcelain').stdout.strip(): return True
    git('commit', '-q', '-m', msg)
    r = git('push', '-q', 'origin', 'HEAD:main', check=False)
    return not r.returncode


def status():
    sync(); d, c = done(), claims()
    print('آماده:', fa(d) if d else '—'); print('در دست کار:', fa(sorted(set(c) - set(d))) or '—')
    ok = ready() if os.environ.get('REF_PIN') else list(range(1, NCH + 1))
    print('آزاد:', fa([n for n in range(1, NCH + 1) if n not in d and n not in c and n in ok]) or '—')
    print('منتظر متن وایس:', fa([n for n in range(1, NCH + 1) if n not in d and n not in ok]) or '—')


def ready():
    """فصل‌هایی که متن همهٔ وایس‌هایشان در بستهٔ راهنما هست (متن وایس‌ها کم‌کم اضافه می‌شود)."""
    t = tempfile.mkdtemp(); ref('open', R + '/guide.bin', t); have = set(os.listdir(t))
    plan = json.load(open(t + '/plan.json', encoding='utf8')); shutil.rmtree(t)
    return [c['n'] for c in plan['chapters'] if all('tr-%03d.txt' % v in have for v in c['voices'])]


def start(n):
    for k in range(6):
        sync(); d, c = done(), claims(); ok = ready()
        if n == 'next':
            free = [x for x in range(1, NCH + 1) if x not in d and x not in c]
            if not free:
                if len(d) == NCH and not os.path.exists(os.path.join(ROOT, R, 'final.done')):
                    os.makedirs(W, exist_ok=True); ref('open', R + '/guide.bin', W)
                    print('هر ۱۱ فصل منتشر شده. کار پایانی مانده: بخش «بعد از فصل ۱۱» در %s/GUIDE.md را انجام بده و آخرش فایل خالی %s/final.done را بساز و push کن.' % (W, R))
                else: print('فصل آزادی نمانده' + ('؛ کار پایانی هم انجام شده.' if len(d) == NCH else ' (بقیه دست چت‌های دیگر است).'))
                return
            free = [x for x in free if x in ok]
            if not free: print('فصل آزادی هست ولی متن وایس‌هایش هنوز آماده نشده؛ بعداً دوباره start next بزن.'); return
            m = free[0]
        else:
            m = int(n)
            if m not in ok: print('متن وایس‌های فصل %d هنوز کامل نیست؛ amar.py start next' % m); return
            if m in c and m not in d: print('این فصل دست چت دیگری است؛ amar.py start next'); return
        p = os.path.join(ROOT, R, 'claim'); os.makedirs(p, exist_ok=True); open(os.path.join(p, '%02d' % m), 'w').write(str(time.time()))
        if push('آمار: فصل %d در دست کار' % m): break
    else: raise RuntimeError('رزرو نشد')
    os.makedirs(W, exist_ok=True)
    ref('open', R + '/guide.bin', W)
    for f in os.listdir(W):   # بسته تخت است: tr-012.txt و ph-009_0.jpg به پوشهٔ خودشان می‌روند
        for pre, d in (('tr-', 'tr'), ('ph-', 'photo')):
            if f.startswith(pre): os.makedirs(os.path.join(W, d), exist_ok=True); shutil.move(os.path.join(W, f), os.path.join(W, d, f[len(pre):]))
    for x in done():
        t = tempfile.mkdtemp(); ref('open', '%s/ch/%02d.bin' % (R, x), t)
        os.makedirs(W + '/ch', exist_ok=True); os.makedirs(W + '/fig', exist_ok=True)
        for f in os.listdir(t): shutil.copy(os.path.join(t, f), os.path.join(W, 'ch' if f.endswith('.am') else 'fig', f))
    neuro()
    print('فصل %d رزرو شد. پوشهٔ کار: %s  (اول GUIDE.md را کامل بخوان؛ مواد فصل: python3 tools/amar/amar.py mat %d ؛ فصل نمونه: ch/01.am)' % (m, W, m))


def neuro():
    if not os.path.exists(W + '/neuro.html'):   # نورولوژی کتاب عمومی است: با رمز عمومی (PUB_PIN) باز می‌شود، نه رمز شخصی
        for p in (os.environ.get('PUB_PIN'), os.environ['REF_PIN']):
            if p and not subprocess.run([PY, os.path.join(ROOT, 'tools/lock.py'), 'decrypt', p, os.path.join(ROOT, 'books/neuro.bin'), W + '/neuro.html']).returncode: return
        sys.exit('کتاب نورولوژی باز نشد: PUB_PIN (رمز عمومی، در حافظه) را هم بده')


def build(src, out):
    r = subprocess.run([PY, os.path.join(ROOT, 'tools/amar/build.py'), W + '/neuro.html', src, out], capture_output=True, text=True)
    print(r.stdout.strip() or r.stderr[-1500:]);
    if r.returncode: sys.exit(1)
    return r.stdout


def cover(n):
    """کنترل پوشش: وایس‌های فصل که #V ندارند و تست‌هایی که #Q ندارند."""
    plan = json.load(open(W + '/plan.json', encoding='utf8')); posts = {p['id']: p for p in json.load(open(W + '/posts.json', encoding='utf8'))}
    c = next(x for x in plan['chapters'] if x['n'] == n); t = open('%s/ch/%02d.am' % (W, n), encoding='utf8').read()
    vs = set(int(x) for x in re.findall(r'^#V (\d+)', t, re.M)); qs = set(int(x) for x in re.findall(r'^#Q (\d+)', t, re.M))
    mv = [i for i in c['voices'] if i not in vs]; xv = sorted(vs - set(c['voices']))
    ql = [i for i in c['posts'] if not posts[i].get('voice') and '؟' in (posts[i].get('text') or '') and len(posts[i]['text']) > 60]
    mq = [i for i in ql if i not in qs]
    print('پوشش فصل %d: %d وایس از %d، %d تست #Q' % (n, len(vs & set(c['voices'])), len(c['voices']), len(qs)))
    if mv: print('  وایس‌های بدون #V (باید بیایند، مگر وایس مشترکی که سهم این فصل را ندارد):', mv)
    if xv: print('  #V بیرون از نقشهٔ این فصل:', xv)
    if mq: print('  پست‌های سؤال‌مانند بدون #Q (مطمئن شو #EX شده‌اند):', mq)
    return not mv


def shot(n):
    neuro(); out = W + '/out.html'; build(W, out)
    cover(n)
    code = r'''
import asyncio,sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--no-sandbox']);c=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,is_mobile=True,has_touch=True)
        pg=await c.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto('file://%s');await pg.wait_for_timeout(900)
        ids=await pg.evaluate("n=>[...document.querySelectorAll('#c'+n+' h3[id], #c'+n+' .algo, #c'+n+' .svf, #c'+n+' .exb, #c'+n+' .q')].map((e,i)=>{if(!e.id)e.id='x'+n+'-'+i;return e.id})",%d)
        pick=['c%d']+ids[::max(1,len(ids)//9)][:10]
        for i,s in enumerate(pick):
            await pg.evaluate("s=>{document.getElementById(s).scrollIntoView({block:'start'});window.scrollBy(0,-12)}",s);await pg.wait_for_timeout(500)
            await pg.screenshot(path='%s/shot-%%02d.jpg'%%i,type='jpeg',quality=60)
        print('خطا:',errs,'عکس:',len(pick))
        await b.close()
asyncio.run(main())''' % (out, n, n, W)
    subprocess.run([PY, '-c', code], check=True)


def publish(n):
    assert os.path.exists('%s/ch/%02d.am' % (W, n)), 'فایل فصل نیست'
    assert os.environ.get('PUB_PIN'), 'PUB_PIN (رمز عمومی، در حافظه) را بده'
    neuro()
    for k in range(8):
        sync()
        t = tempfile.mkdtemp(); shutil.copy('%s/ch/%02d.am' % (W, n), t)
        for f in glob.glob('%s/fig/c%d-*.svg' % (W, n)): shutil.copy(f, t)
        os.makedirs(os.path.join(ROOT, R, 'ch'), exist_ok=True); ref('pack', t, '%s/ch/%02d.bin' % (R, n))
        src = tempfile.mkdtemp(); os.makedirs(src + '/ch'); os.makedirs(src + '/fig')
        for x in done():
            u = tempfile.mkdtemp(); ref('open', '%s/ch/%02d.bin' % (R, x), u)
            for f in os.listdir(u): shutil.copy(os.path.join(u, f), os.path.join(src, 'ch' if f.endswith('.am') else 'fig', f))
        shutil.copy(W + '/voices.json', src)
        out = os.path.join(tempfile.mkdtemp(), 'amar.html'); log = build(src, out)
        m = re.search(r'(\d+) فصل، (\d+) تست', log); meta = dict(META, sub='درس و تست با وایس · %s فصل از %s · %s تست' % (fa(m.group(1)), fa(NCH), fa(m.group(2))) if int(m.group(1)) < NCH else 'درس و تست با وایس · %s فصل · %s تست' % (fa(NCH), fa(m.group(2))))
        subprocess.run([PY, os.path.join(ROOT, 'tools/lock.py'), 'add', os.environ['PUB_PIN'], out, json.dumps(meta, ensure_ascii=False)], check=True, cwd=ROOT)
        if len(done()) == NCH: subprocess.run([PY, os.path.join(ROOT, 'tools/sumcopy.py'), 'amar-sum'], check=True, cwd=ROOT)
        c = os.path.join(ROOT, R, 'claim', '%02d' % n)
        if os.path.exists(c): os.remove(c)
        if push('آمار پزشکی: فصل %d' % n):
            print('منتشر شد: فصل %d (کتاب «آمار پزشکی»، قفسهٔ «درسنامه و تست» با رمز عمومی؛ دکمهٔ بروزرسانی کتابخونه)' % n); return
        time.sleep(5 + k * 3)
    raise RuntimeError('انتشار نشد؛ دوباره publish بزن')


def mat(n):
    """مواد خام یک فصل را به ترتیب کانال در یک فایل می‌ریزد: W/mat-NN.txt (متن پست‌ها، متن وایس‌ها، نام عکس‌ها)."""
    plan = json.load(open(W + '/plan.json', encoding='utf8')); posts = {p['id']: p for p in json.load(open(W + '/posts.json', encoding='utf8'))}
    c = next(x for x in plan['chapters'] if x['n'] == n); o = ['# فصل %d: %s' % (n, c['title']), c.get('note', ''), '']
    for i in c['posts']:
        p = posts[i]; o.append('=== پست %d ===' % i)
        if p.get('text'): o.append('[متن پست]\n' + p['text'])
        for k, _ in enumerate(p.get('photos', [])): o.append('[عکس] photo/%03d_%d.jpg  (با Read نگاهش کن)' % (i, k))
        if p.get('voice'):
            o.append('[وایس %s]  در کتاب: #V %d' % (p.get('dur'), i)); o.append(open('%s/tr/%03d.txt' % (W, i), encoding='utf8').read().strip())
        o.append('')
    f = '%s/mat-%02d.txt' % (W, n); open(f, 'w', encoding='utf8').write('\n'.join(o)); print(f, '%d پست، %d نویسه' % (len(c['posts']), sum(len(x) for x in o)))


def release(n):
    sync(); c = os.path.join(ROOT, R, 'claim', '%02d' % n)
    if os.path.exists(c): os.remove(c); push('آمار: فصل %d آزاد شد' % n)


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    if a[0] != 'status' and not os.environ.get('REF_PIN'): sys.exit('REF_PIN را بده (رمز شخصی، در حافظه)')
    {'status': status, 'start': lambda: start(a[1]), 'shot': lambda: shot(int(a[1])), 'publish': lambda: publish(int(a[1])), 'release': lambda: release(int(a[1])), 'mat': lambda: mat(int(a[1]))}[a[0]]()
