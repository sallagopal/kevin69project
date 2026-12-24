#!/usr/bin/env python3
"""«خودت رو بسنج» کامل (شاخهٔ quiz، tools/sumquiz.py) داخل جمع‌بندی‌های خودِ کتاب‌ها: نورولوژی، جراحی، ارولوژی، عفونی، چشم، گوارش.
  REF_PIN='رمز شخصی' python3 tools/inquiz.py [neuro-sum …]     کتاب اصلیِ هر کدام تازه می‌شود (فقط اگر چیزی عوض شده باشد)
  REF_PIN=… python3 tools/inquiz.py -o DIR [ID …]               فقط می‌سازد
کتابی که سؤال همهٔ فصل‌هایش آماده نیست رد می‌شود. sumquiz.py (بعد از آخرین فصل) و sumcopy.py خودشان این را صدا می‌زنند.
هر چه اضافه می‌شود بین <!--iq--> و <!--/iq--> است؛ clean() دقیقاً کتاب قبلی را برمی‌گرداند. ظاهر و رفتار: sumshell/inbook.css و inbook.js.
"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + '/sumshell']
import lock, sumcopy, sumshell
W = lambda x: '<!--iq-->' + x + '<!--/iq-->'
clean = lambda s: re.sub(r'<!--iq-->.*?<!--/iq-->', '', s, flags=re.S)
norm = lambda t: re.sub(r'[\s\u200c]+', '', sumshell.plain(t))


def backcss(s):
    """استایل دکمهٔ «برگشت به جمع‌بندی» خود کتاب، برای دکمهٔ «برگشت به سؤال‌ها»"""
    def walk(css, at=''):
        for h, b in sumcopy.rules(css):
            if b is None: continue
            if h.startswith('@media'): yield from walk(b, h)
            elif '#sumBack' in h:
                q = ','.join(z.replace('#sumBack', '#iqBack') for z in sumcopy.split(h) if '#sumBack' in z); yield at or '-', q + '{' + b + '}'
    return list(walk(re.sub(r'@font-face\s*\{[^}]*\}', '', '\n'.join(re.findall(r'<style[^>]*>(.*?)</style>', s, re.S)))))


def put(s, i, Q, shelf):
    """s: صفحهٔ کتاب اصلی، i: شناسهٔ جمع‌بندی، Q: سؤال‌ها، shelf: فصل‌های نسخهٔ قفسه (برای کنترل اینکه شمارهٔ بخش‌ها یکی است)"""
    c = sumcopy.B[i]; s = clean(s); book = json.JSONDecoder().raw_decode(s, s.index('window.BOOK=') + 12)[0]; hide = ''; data = {}
    for ch in book:
        m = next((m for m in (re.search(rf'<section class="{c["sec"]}" id="{re.escape(t["id"])}">', s) for t in ch['topics']) if m), None)
        if not m: continue
        n = int(re.search(r'\d+', ch['id'])[0]); x = sumshell.element(s, m.start()); q = Q[n]; T = []
        for k in re.finditer(r'<div class="ss"[^>]*>', x): T.append(sumshell.plain(sumshell.element(x, x.index('<span class="tt">', k.start()))))
        S = [sumshell.plain(z[1]) for z in next(z for z in shelf if z['n'] == n)['s']]
        if T and T[-1].startswith(sumshell.QUIZ):  # نسخهٔ کوتاه قبلی پنهان می‌شود، پاک نمی‌شود (هایلایت‌ها به جای متن بسته‌اند)
            T.pop(); o = re.findall(r'<h3 class="ssh" id="([^"]+)"', x)[-1]; hide += f'.ss:has(>#{o}){{display:none!important}}'
        S = [z for z in S if not z.startswith(sumshell.QUIZ)]
        nav = re.search(r'<nav class="[^"]*snv">(.*?)</nav>', x, re.S)  # کتاب‌هایی که فهرست بخش‌ها را دارند: تیتر کوتاه همان فهرست معیار است
        if nav: T = [z for z in map(sumshell.plain, re.findall(r'<a\b[^>]*>(.*?)</a>', nav[1], re.S)) if not z.startswith(sumshell.QUIZ)] if len(T) == nav[1].count('<a ') - bool(sumshell.QUIZ in nav[1]) else T
        assert list(map(norm, T)) == list(map(norm, S)), (i, n, T, S); assert max(z['s'] for z in q) <= len(T), (i, n)
        y = x
        if 'snv' not in y:
            h = sumshell.element(y, y.index('<div class="sumhero"')); y = y.replace(h, h + W(f'<a class="iq-go ui" href="#iq-{n}" style="--iqb:{c["color"]}">خودت رو بسنج</a>'), 1)
        box = W(f'<div class="iq ui" id="iq-{n}" data-b="{i}" data-n="{n}" style="--iqb:{c["color"]}"></div>')
        e = re.search(r'(?:<div class="ckp ui"[^>]*></div>)?\s*</section>$', y).start(); y = y[:e] + box + y[e:]
        s = s[:m.start()] + y + s[m.start() + len(x):]; data[n] = q
    assert sorted(data) == sorted(z for z in Q if z in data) and len(data) == s.count('class="iq ui"')
    back = '\n'.join((h + '{' + b + '}' if h[0] == '@' else b) for h, b in backcss(s))
    css = sumshell.rd('inbook.css') + back + '\n' + hide; js = json.dumps({i: data}, ensure_ascii=False).replace('</', '<\\/')
    k = s.index('</head>'); s = s[:k] + W(f'<style id="iqCss">{css}</style>') + s[k:]
    k = s.index('</main>') + 7; s = s[:k] + W(f'<script id="iqD" type="application/json">{js}</script><script id="iqJs">{sumshell.rd("inbook.js")}</script>') + s[k:]
    return s, len(data), sum(map(len, data.values()))


def main(a):
    if a and a[0] in ('-h', '--help'): sys.exit(__doc__)
    out = None; did = []
    if a and a[0] == '-o': out, a = a[1], a[2:]
    d = lock.load(); prv, cat = lock.hidden(d, os.environ['REF_PIN']); pub = lock.unb64(cat['s'])
    def look(i):
        for k, l in ((pub, d['books']), (prv, cat['books'])):
            for b in l:
                if b['id'] == i: return k, b
        return None, None
    for i in a or sumcopy.B:
        if i not in sumcopy.B: continue
        c = sumcopy.B[i]; kb, m = look(c['src']); ks, z = look(i)
        if not m or not z: print(i, 'در کتابخونه نیست'); continue
        shelf = json.loads(re.search(r'<script id="sx-src" type="application/json">(.*?)</script>', lock.read_book(ks, z).decode(), re.S)[1])['ch']; Q = sumshell.quizzes(i)
        if len(Q) < len(shelf): print(c['src'], f'هنوز کامل نیست: {len(Q)} فصل از {len(shelf)}'); continue
        old = lock.read_book(kb, m).decode(); new, nc, nq = put(old, i, Q, shelf); assert clean(new) == clean(old)
        if out: open(os.path.join(out, c['src'] + '.html'), 'w', encoding='utf8').write(new); print(c['src'], nc, 'فصل،', nq, 'سؤال'); continue
        if new == old: print(c['src'], 'همان قبلی است'); continue
        m['v'] = m.get('v', 1) + 1; lock.write_book(kb, new.encode(), m)
        if kb is prv: lock.put_hidden(d, prv, cat)
        lock.save(d); did.append(m['id']); print(c['src'], nc, 'فصل،', nq, 'سؤال اضافه شد')
    if did and os.path.exists(os.path.join(lock.ROOT, 'refs', 'share.bin')) and os.path.exists(os.path.join(lock.ROOT, 'exams', 'books.json')):
        import share; lock.ks = lambda *_: pub; share.run('sync', '')  # کلید فایل عوض شده؛ نسخهٔ exams/ هم باید کلید تازه را بگیرد


if __name__ == '__main__': main(sys.argv[1:])
