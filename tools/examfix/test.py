#!/usr/bin/env python3
"""کنترل نهایی یک کتاب آزمون بعد از اصلاح.
  PIN=… PUB=… python3 tools/examfix/test.py COURSE [snap]
  snap   قبل از هر اصلاحی بزن: اثر انگشت همهٔ سؤال‌ها را در FX_WORK/COURSE/before.json نگه می‌دارد (apply.py خودش اگر نباشد می‌سازد)
بدون snap: ۱) کتاب منتشرشده را از خود کتابخونه باز می‌کند ۲) با before مقایسه می‌کند (تعداد و ترتیب شناسه‌ها باید همان باشد؛ فهرست سؤال‌های عوض‌شده چاپ می‌شود)
  ۳) در مرورگر ۳۹۰ پیکسلی همهٔ سؤال‌های عوض‌شده و ۴۰ سؤال تصادفی را باز می‌کند: خطای صفحه، عکسِ بازنشدنی، بیرون‌زدگی افقی ۴) از دو سه سؤالِ عوض‌شده عکس می‌گیرد (shots/)."""
import hashlib, json, os, random, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fxlib as fx
import exambook, exams


def fp(q): return hashlib.md5(json.dumps({k: v for k, v in q.items() if k != 'pw'}, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def snap(c, book=None):
    book = book or fx.load(c)[2]; f = os.path.join(fx.wdir(c), 'before.json')
    json.dump([[q['i'], fp(q)] for s, n, q in fx.questions(book)], open(f, 'w')); return f


def main(c):
    d = fx.wdir(c); bf = os.path.join(d, 'before.json'); m, pm, book = fx.load(c)
    now = [[q['i'], fp(q)] for s, n, q in fx.questions(book)]; changed = []
    if os.path.exists(bf):
        old = json.load(open(bf)); assert [a for a, _ in old] == [a for a, _ in now], 'شناسه‌ها یا ترتیبشان عوض شده!'
        changed = [a for (a, h), (_, h2) in zip(old, now) if h != h2]
    print(f'{len(now)} سؤال؛ عوض‌شده نسبت به قبل: {len(changed)}', changed[:60])
    html = os.path.join(d, 'book.html'); b = dict(book); b.pop('pubmig', None); exambook.build(b, html)
    # فایل منتشرشده باید همین کتاب باشد
    chk = os.path.join(d, 'pub.html'); exams.lock('decrypt', exams.PUB, os.path.join(fx.ROOT, 'books', pm['file']), chk)
    pubq = {q['i']: fp(q) for s in exambook.load(chk)['sets'] for q in s['q']}; os.remove(chk)
    assert all(pubq.get(a) == h for a, h in now), 'فایل منتشرشده با کتاب نمی‌خواند'
    ids = [a for a, _ in now]; random.seed(1); pick = list(dict.fromkeys(changed + random.sample(ids, min(40, len(ids)))))
    from playwright.sync_api import sync_playwright
    sd = fx.wdir(c, 'shots')
    with sync_playwright() as p:
        br = p.chromium.launch(); pg = br.new_page(viewport={'width': 390, 'height': 844}); er = []
        pg.on('pageerror', lambda e: er.append(str(e))); pg.goto('file://' + html)
        r = pg.evaluate('''async(ids)=>{let bad=[],im=0,ov=[];for(const k of ids){const i=idx[k];V={e:null,p:0,l:[i],t:'t',sh:{[i]:1}};q();
          if(app.textContent.includes('undefined'))bad.push(k);
          for(const m of app.querySelectorAll('img')){im++;try{m.loading='eager';await m.decode()}catch(e){bad.push(k)}}
          if(document.documentElement.scrollWidth>392)ov.push(k)}return {bad,im,ov}}''', pick)
        for k in changed[:3]:
            pg.evaluate('''k=>{const i=idx[k];V={e:null,p:0,l:[i],t:'t',sh:{[i]:1}};q()}''', k); pg.wait_for_timeout(300)
            pg.screenshot(path=os.path.join(sd, k + '.png'), full_page=True)
        br.close()
    print('خطای صفحه:', er[:3], '| خراب:', r['bad'][:10], '| عکس:', r['im'], '| بیرون‌زدگی:', r['ov'][:10])
    ok = not er and not r['bad'] and not r['ov']; print('✔ سالم' if ok else '✘ ایراد دارد'); print('عکس‌ها:', sd)
    return ok


if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[2] == 'snap': print(snap(sys.argv[1]))
    elif len(sys.argv) == 2: sys.exit(0 if main(sys.argv[1]) else 1)
    else: print(__doc__)
