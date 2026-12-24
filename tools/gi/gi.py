#!/usr/bin/env python3
"""کار چند چت هم‌زمان روی کتاب «گوارش و کبد» (بازنویسی QB). هر فصل فایل قفل‌دار خودش را دارد: refs/gi-book/ch/NN.bin
رمز شخصی از متغیر محیطی REF_PIN خوانده می‌شود.
  status            فصل‌های آماده، در دست کار و آزاد
  start N | next    فصل را رزرو می‌کند و پوشهٔ کار را در /home/claude/gi-work می‌سازد (متن خام، کلیدها، PDF، راهنما، فصل‌های آماده)
  shot N            ساخت محلی و عکس گوشی از سرفصل، وسط و جمع‌بندی فصل (‎/home/claude/gi-work/shot-*.jpg)
  publish N         فصل را قفل می‌کند، کل کتاب را از همهٔ فصل‌های آماده روی تازه‌ترین main می‌سازد و در کتابخونه می‌گذارد
  release N         پس دادن فصل رزروشده
  rebuild           کل کتاب را از فصل‌های منتشرشده دوباره می‌سازد (بعد از تغییر skin.css یا build.py؛ اول خود تغییر را روی main بفرست) و نسخهٔ قفسهٔ جمع‌بندی (gi-sum) را هم تازه می‌کند
"""
import glob, json, os, re, shutil, subprocess, sys, tempfile, time
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W = '/home/claude/gi-work'
R = 'refs/gi-book'
NCH = 16
META = {'id': 'gi', 'title': 'گوارش و کبد', 'shelf': 'درسنامه و تست', 'color': '#b9744f', 'icon': 'stomach', 'path': 'gi.html'}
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
    git('add', '-A', R, 'books', 'books.json')
    if not git('status', '--porcelain').stdout.strip(): return True
    git('commit', '-q', '-m', msg)
    r = git('push', '-q', 'origin', 'HEAD:main', check=False)
    return not r.returncode


def status():
    sync(); d, c = done(), claims()
    print('آماده:', fa(d) if d else '—'); print('در دست کار:', fa(sorted(set(c) - set(d))) or '—')
    print('آزاد:', fa([n for n in range(1, NCH + 1) if n not in d and n not in c]))


def start(n):
    for k in range(6):
        sync(); d, c = done(), claims()
        if n == 'next':
            free = [x for x in range(1, NCH + 1) if x not in d and x not in c]
            if not free: print('فصل آزادی نمانده.'); return
            m = free[0]
        else:
            m = int(n)
            if m in c and m not in d: print('این فصل دست چت دیگری است؛ gi.py start next'); return
        p = os.path.join(ROOT, R, 'claim'); os.makedirs(p, exist_ok=True); open(os.path.join(p, '%02d' % m), 'w').write(str(time.time()))
        if push('گوارش: فصل %d در دست کار' % m): break
    else: raise RuntimeError('رزرو نشد')
    os.makedirs(W, exist_ok=True)
    ref('open', R + '/guide.bin', W)
    for x in done():
        t = tempfile.mkdtemp(); ref('open', '%s/ch/%02d.bin' % (R, x), t)
        os.makedirs(W + '/ch', exist_ok=True); os.makedirs(W + '/fig', exist_ok=True)
        for f in os.listdir(t): shutil.copy(os.path.join(t, f), os.path.join(W, 'ch' if f.endswith('.gi') else 'fig', f))
    if not os.path.exists(W + '/book.pdf'):
        t = tempfile.mkdtemp(); ref('open', 'refs/gi-scan.bin', t); shutil.copy(t + '/book.pdf', W + '/book.pdf')
    neuro()
    print('فصل %d رزرو شد. پوشهٔ کار: %s  (اول GUIDE.md را کامل بخوان؛ متن خام: raw-ch%02d.txt؛ فصل نمونه: ch/01.gi)' % (m, W, m))


def neuro():
    if not os.path.exists(W + '/neuro.html'):   # نورولوژی کتاب عمومی است: با رمز عمومی (PUB_PIN) باز می‌شود، نه رمز شخصی
        for p in (os.environ.get('PUB_PIN'), os.environ['REF_PIN']):
            if p and not subprocess.run([PY, os.path.join(ROOT, 'tools/lock.py'), 'decrypt', p, os.path.join(ROOT, 'books/neuro.bin'), W + '/neuro.html']).returncode: return
        sys.exit('کتاب نورولوژی باز نشد: PUB_PIN (رمز عمومی، در حافظه) را هم بده')


def build(src, out):
    r = subprocess.run([PY, os.path.join(ROOT, 'tools/gi/build.py'), W + '/neuro.html', src, out], capture_output=True, text=True)
    print(r.stdout.strip() or r.stderr[-1500:]);
    if r.returncode: sys.exit(1)
    return r.stdout


def shot(n):
    neuro(); out = W + '/out.html'; build(W, out)
    code = r'''
import asyncio,sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--no-sandbox']);c=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,is_mobile=True,has_touch=True)
        pg=await c.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto('file://%s');await pg.wait_for_timeout(900)
        ids=await pg.evaluate("n=>[...document.querySelectorAll('#c'+n+' h3[id], #c'+n+' .algo, #c'+n+' .dam')].map((e,i)=>{if(!e.id)e.id='x'+n+'-'+i;return e.id})",%d)
        pick=['c%d']+ids[::max(1,len(ids)//7)][:8]
        for i,s in enumerate(pick):
            await pg.evaluate("s=>{document.getElementById(s).scrollIntoView({block:'start'});window.scrollBy(0,-12)}",s);await pg.wait_for_timeout(500)
            await pg.screenshot(path='%s/shot-%%02d.jpg'%%i,type='jpeg',quality=60)
        print('خطا:',errs,'عکس:',len(pick))
        await b.close()
asyncio.run(main())''' % (out, n, n, W)
    subprocess.run([PY, '-c', code], check=True)


def publish(n):
    assert os.path.exists('%s/ch/%02d.gi' % (W, n)), 'فایل فصل نیست'
    neuro()
    for k in range(8):
        sync()
        t = tempfile.mkdtemp(); shutil.copy('%s/ch/%02d.gi' % (W, n), t)
        for f in glob.glob('%s/fig/c%d-*.jpg' % (W, n)): shutil.copy(f, t)
        os.makedirs(os.path.join(ROOT, R, 'ch'), exist_ok=True); ref('pack', t, '%s/ch/%02d.bin' % (R, n))
        src = tempfile.mkdtemp(); os.makedirs(src + '/ch'); os.makedirs(src + '/fig')
        for x in done():
            u = tempfile.mkdtemp(); ref('open', '%s/ch/%02d.bin' % (R, x), u)
            for f in os.listdir(u): shutil.copy(os.path.join(u, f), os.path.join(src, 'ch' if f.endswith('.gi') else 'fig', f))
        out = os.path.join(tempfile.mkdtemp(), 'gi.html'); log = build(src, out)
        m = re.search(r'(\d+) فصل، (\d+) تست', log); meta = dict(META, sub='QB بازنویسی · %s فصل از ۱۶ · %s تست' % (fa(m.group(1)), fa(m.group(2))) if int(m.group(1)) < NCH else 'QB بازنویسی · ۱۶ فصل · %s تست' % fa(m.group(2)))
        subprocess.run([PY, os.path.join(ROOT, 'tools/lock.py'), 'add-hidden', os.environ['REF_PIN'], out, json.dumps(meta, ensure_ascii=False)], check=True, cwd=ROOT)
        c = os.path.join(ROOT, R, 'claim', '%02d' % n)
        if os.path.exists(c): os.remove(c)
        if push('گوارش و کبد: فصل %d' % n):
            print('منتشر شد: فصل %d (کتاب «گوارش و کبد»، بخش شخصی؛ دکمهٔ بروزرسانی کتابخونه)' % n); return
        time.sleep(5 + k * 3)
    raise RuntimeError('انتشار نشد؛ دوباره publish بزن')


def rebuild():
    neuro()
    for k in range(8):
        sync()
        src = tempfile.mkdtemp(); os.makedirs(src + '/ch'); os.makedirs(src + '/fig')
        for x in done():
            u = tempfile.mkdtemp(); ref('open', '%s/ch/%02d.bin' % (R, x), u)
            for f in os.listdir(u): shutil.copy(os.path.join(u, f), os.path.join(src, 'ch' if f.endswith('.gi') else 'fig', f))
        out = os.path.join(tempfile.mkdtemp(), 'gi.html'); log = build(src, out)
        m = re.search(r'(\d+) فصل، (\d+) تست', log); assert int(m.group(1)) == NCH, 'همهٔ فصل‌ها منتشر نشده‌اند'
        meta = dict(META, sub='QB بازنویسی · ۱۶ فصل · %s تست' % fa(m.group(2)))
        subprocess.run([PY, os.path.join(ROOT, 'tools/lock.py'), 'add-hidden', os.environ['REF_PIN'], out, json.dumps(meta, ensure_ascii=False)], check=True, cwd=ROOT)
        subprocess.run([PY, os.path.join(ROOT, 'tools/sumcopy.py'), 'gi-sum'], check=True, cwd=ROOT)
        if push('گوارش و کبد: ساخت دوبارهٔ کل کتاب'):
            print('منتشر شد: کتاب «گوارش و کبد» و «جمع‌بندی گوارش و کبد» (دکمهٔ بروزرسانی کتابخونه)'); return
        time.sleep(5 + k * 3)
    raise RuntimeError('انتشار نشد؛ دوباره rebuild بزن')


def release(n):
    sync(); c = os.path.join(ROOT, R, 'claim', '%02d' % n)
    if os.path.exists(c): os.remove(c); push('گوارش: فصل %d آزاد شد' % n)


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    if a[0] != 'status' and not os.environ.get('REF_PIN'): sys.exit('REF_PIN را بده (رمز شخصی، در حافظه)')
    {'status': status, 'start': lambda: start(a[1]), 'shot': lambda: shot(int(a[1])), 'publish': lambda: publish(int(a[1])), 'release': lambda: release(int(a[1])), 'rebuild': rebuild}[a[0]]()
