#!/usr/bin/env python3
"""نسخهٔ جدای جمع‌بندی‌هایی که داخل خود کتاب‌ها هستند، برای قفسهٔ «جمع‌بندی». خود کتاب‌ها دست نمی‌خورند.
  REF_PIN='رمز شخصی' python3 tools/sumcopy.py            همهٔ کتاب‌های زیر را از روی کتاب اصلی دوباره می‌سازد (فقط اگر متنی عوض شده باشد)
  REF_PIN=… python3 tools/sumcopy.py surg-sum eye-sum    فقط همین‌ها
  REF_PIN=… python3 tools/sumcopy.py -o DIR [ID …]       فقط می‌سازد و در DIR می‌گذارد، بدون دست زدن به books.json
کتابی که در بخش شخصی است (مثل gi) نسخهٔ جمع‌بندی‌اش هم در بخش شخصی می‌نشیند؛ بعد از lock.py open-public همان نسخهٔ عمومی تازه می‌شود.
بعد از هر تغییری در جمع‌بندیِ داخل جراحی، نورولوژی، ارولوژی، عفونی، چشم، گوارش یا آمار، این را بزن تا نسخهٔ قفسهٔ جمع‌بندی هم تازه شود.
«جمع‌بندی جراحی» علاوه بر ۱۶ فصلِ داخل لارنس، ۹ فصل کیوبی جراحی ۱ (refs/surg1-sum) را هم دارد؛ PLUS پایین را ببین.
متن عوض نمی‌شود. فقط لینک‌های «درسنامه» (که به خود کتاب می‌رفتند) و شمارهٔ بخشِ اول تیترهای جراحی برداشته می‌شوند.
"""
import html as H, json, os, re, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lock, sumshell

R = lambda src, title, color, icon, frm, sec, wrap, **k: dict(src=src, title=title, color=color, icon=icon, frm=frm, sec=sec, wrap=wrap, **k)
B = {
    'surg-sum': R('surgery', 'جمع‌بندی جراحی', '#b5452f', 'scalpel', 'جراحی لارنس', 'sumwrap topic', ('wrap', 'chapter'), quiz=1),
    'neuro-sum': R('neuro', 'جمع‌بندی نورولوژی', '#5a47b8', 'brain', 'نورولوژی', 'topic sumtop', ('page', 'chapter')),
    'uro-sum': R('uro-atropine-2', 'جمع‌بندی ارولوژی', '#6a3fe0', 'kidney', 'ارولوژی آتروپین (بازنویسی)', 'sumwrap topic', ('wrap', 'chapter rw')),
    'inf-sum': R('infectious', 'جمع‌بندی عفونی', '#2e7d4f', 'microbe', 'بانک سؤال عفونی', 'sumwrap topic', ('wrap', 'chapter rw'), day=1),
    'eye-sum': R('ophthalmology', 'جمع‌بندی چشم', '#6f64e6', 'eye', 'تست تکمیلی چشم‌پزشکی', 'sumwrap topic', ('wrap', 'chapter')),
    'gi-sum': R('gi', 'جمع‌بندی گوارش و کبد', '#b9744f', 'stomach', 'گوارش و کبد', 'topic sumtop', ('page', 'chapter')),
    'amar-sum': R('amar', 'جمع‌بندی آمار پزشکی', '#4054c8', 'chart', 'آمار پزشکی', 'topic sumtop', ('page', 'chapter')),
}
# کتاب‌های یکی‌شده: فصل‌های refs/ID هم داخل همین کتاب می‌آیند. n داخلی فصل‌های قبلی عوض نمی‌شود (هایلایت‌ها به آن بسته‌اند)؛
# فصل‌های تازه با n+shift می‌آیند و order ترتیب و شمارهٔ دیده‌شده را می‌سازد (ترتیب خود کیوبی: تروما ۸ و فتق ۱۱).
PLUS = {'surg-sum': dict(id='surg1-sum', shift=16, cls='bk2', frm='کتاب جراحی لارنس و کیوبی جراحی ۱', order=[17, 18, 19, 20, 21, 22, 23, 1, 25, 26, 2, *range(3, 17)])}
PAL = [('#fda4af', '#7c3aed'), ('#86efac', '#0f766e'), ('#fde68a', '#475569'), ('#fdba74', '#be185d'), ('#93c5fd', '#4338ca'), ('#f9a8d4', '#0d9488'), ('#c4b5fd', '#1d4ed8'), ('#fcd34d', '#b45309'), ('#67e8f9', '#6d28d9'), ('#fca5a5', '#9f1239')]
fa = lambda s: str(s).translate(str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹'))
plain = lambda s: re.sub(r'\s+', ' ', re.sub('<[^>]+>', '', s)).strip()

# پوستهٔ مشترک؛ همهٔ نام‌ها با k- شروع می‌شوند تا با استایل خود کتاب قاطی نشوند
SHELL = '''
html{--kb:#0d0e11;--kc:#16171b;--kl:#303239;--kt:#e9eaee;--km:#a9acb6;--kh:#fff;--kx:#fff;scroll-behavior:smooth;-webkit-text-size-adjust:100%}
html.day{--kb:#f3f4f7;--kc:#fff;--kl:#dcdfe6;--kt:#23262e;--km:#5d6270;--kh:#12141a;--kx:#000}
body{overflow-x:clip}body.k-in{background:var(--kb)!important}
[hidden]{display:none!important}
.k-bar{position:absolute;z-index:5;top:12px;right:12px;display:flex;gap:8px}
.k-bar button{all:unset;box-sizing:border-box;font:700 13.6px/1 Estedad;color:var(--kt);background:var(--kc);border:1px solid var(--kl);border-radius:999px;padding:11px 16px;cursor:pointer}
#k-home{max-width:760px;margin:auto;padding:62px 12px 60px;font:400 16px/1.95 Estedad;color:var(--kt)}
main.k-main{padding-top:62px!important;padding-bottom:60px!important;margin-top:0!important}
.k-main article{margin:0!important;padding:0!important;border:0!important}.k-main article>section{margin-top:0!important}
.k-hero{position:relative;overflow:hidden;border-radius:22px;padding:22px 18px 18px;color:#fff;background:radial-gradient(420px 220px at 100% -20%,color-mix(in srgb,#ffbe5c 45%,transparent),transparent 70%),radial-gradient(380px 220px at 0 115%,color-mix(in srgb,#4c8cff 52%,transparent),transparent 70%),linear-gradient(135deg,#14122c,#2a3a6b 52%,#15172a)}
.k-hero::before{content:"";position:absolute;left:-50px;top:-50px;width:190px;height:190px;border-radius:50%;border:28px solid rgba(255,255,255,.06)}
.k-hero>*{position:relative}.k-hero span{font-weight:700;font-size:14px;color:#cfc4ff}.k-hero div{margin:0;font:900 24.8px/1.6 Estedad;color:#fff}.k-hero p{margin:4px 0 0;color:#e4e0f7}
.k-toc{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:14px 0}@media(min-width:620px){.k-toc{grid-template-columns:repeat(3,1fr)}}
.k-cc{appearance:none;margin:0;overflow:hidden;text-align:right;font:400 16px/1.7 Estedad;color:var(--kt);cursor:pointer;border:1px solid color-mix(in srgb,var(--h2) 38%,var(--kl));border-radius:18px;padding:12px 13px;display:flex;flex-direction:column;gap:3px;background:radial-gradient(200px 110px at 100% 0,color-mix(in srgb,var(--h1) 20%,transparent),transparent 75%),radial-gradient(190px 110px at 0 100%,color-mix(in srgb,var(--h2) 20%,transparent),transparent 75%),var(--kc)}
.k-cc i{font-style:normal;font-weight:900;font-size:20.8px;line-height:1.3;color:color-mix(in srgb,var(--h2) 75%,var(--kx))}.k-cc b{font-weight:700;color:var(--kh);line-height:1.6}.k-cc small{font-size:13.3px;color:var(--km);margin-top:auto}.k-cc.last{outline:2px solid var(--h2)}
.k-nav{display:flex;flex-wrap:wrap;gap:7px;margin:14px 0}.k-nav a{color:var(--kt)!important;text-decoration:none;font:700 14px/1.95 Estedad;border:1px solid color-mix(in srgb,var(--c) 55%,var(--kl));background:var(--kc);border-radius:999px;padding:4px 14px}
.k-pn{display:grid;gap:9px;margin:18px 0}.k-pn button{all:unset;box-sizing:border-box;font:700 15.2px/1.7 Estedad;color:var(--kt);background:var(--kc);border:1px solid var(--kl);border-radius:15px;padding:10px 14px;cursor:pointer}
html.day .k-main .sumhero b{color:#fff}html.day .k-main .sumhero .chip{color:#fff;background:rgba(255,255,255,.2);border-color:rgba(255,255,255,.42)}
.k-main .ss .ck>li::marker{content:""}
.k-main .ss{scroll-margin-top:8px}.k-bar button:focus-visible,.k-cc:focus-visible,.k-nav a:focus-visible,.k-pn button:focus-visible{outline:2px solid #6aa8ff;outline-offset:2px}
@media print{.k-bar,.k-pn,.k-nav{display:none!important}}@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
'''
# کتاب عفونی حالت روز برای جمع‌بندی ندارد؛ از حالت روز ارولوژی (همان قالب) گرفته می‌شود + چند تکهٔ مخصوص خودش
DAY = '''@media screen{html.day .rw .sumwrap .ss .chip:not(.nm,.dq,.no,.ok){background:#f3f2fa;border-color:#d9d5ea;color:#26252c}html.day .rw .sumwrap .ss .chip.ok{background:rgba(16,150,100,.11);border-color:rgba(12,130,85,.4);color:#0b5f40}
html.day .rw .ss .tl .ti{background:#f7f6fc;border-color:#dedaee}html.day .rw .ss .ck>li::before{background:rgba(16,150,100,.16);color:#0b7a52}html.day .rw .ss h4.sub2{color:color-mix(in srgb,var(--c) 68%,#000)}}'''
APP = r'''(function(){var K='%ID%',h=document.documentElement,D=document,b=D.querySelector('.k-th'),hm=D.querySelector('.k-hm'),home=D.getElementById('k-home'),A=[].slice.call(D.querySelectorAll('.k-main>article')),cur=0;
function g(k){try{return localStorage.getItem(K+k)}catch(e){return null}}function s(k,v){try{localStorage.setItem(K+k,v)}catch(e){}}
function t(l){h.classList.toggle('day',l);h.setAttribute('data-theme',l?'light':'dark');b.textContent=l?'حالت شب':'حالت روز'}
t(g('-th')==='light');b.onclick=function(){var l=!h.classList.contains('day');t(l);s('-th',l?'light':'dark')};
function jump(y){h.style.scrollBehavior='auto';scrollTo(0,y);h.style.scrollBehavior=''}
function show(n,top){cur=n;home.hidden=!!n;hm.hidden=!n;D.querySelector('.k-main').hidden=!n;D.body.classList.toggle('k-in',!n);A.forEach(function(a){a.hidden=a.id!=='k'+n});s('-ch',n);
D.querySelectorAll('.k-cc').forEach(function(c){c.classList.toggle('last',c.dataset.go===g('-lc'))});if(n)s('-lc',n);jump(top?0:+g('-y'+n)||0)}
D.addEventListener('click',function(e){var x=e.target.closest('[data-go]');if(x)return show(+x.dataset.go,x.closest('.k-pn'));
var r=e.target.closest('[data-rc]');if(r){var d=[].slice.call(r.closest('.sb').querySelectorAll('details.rc')),o=d.some(function(q){return !q.open});d.forEach(function(q){q.open=o});r.textContent=o?'بستن همه':'باز کردن همه'}
var l=e.target.closest('a[href^="#"]');if(l){e.preventDefault();var z=D.getElementById(l.getAttribute('href').slice(1));if(z)z.scrollIntoView()}});
hm.onclick=function(){show(0)};
var st=+g('-ch')||0;if(!D.getElementById('k'+st))st=0;(D.fonts?D.fonts.ready:Promise.resolve()).then(function(){show(st)});
var q;addEventListener('scroll',function(){clearTimeout(q);var n=cur;q=setTimeout(function(){if(n===cur)s('-y'+n,Math.round(scrollY))},250)},{passive:true})})();'''


def URO_CSS():
    """خود کتاب ارولوژی پوستهٔ تازه گرفته؛ جمع‌بندیِ جدایش همان استایل قبلی را نگه می‌دارد"""
    return open(os.path.join(lock.ROOT, 'tools', 'atropine', 'sum-copy.css'), encoding='utf8').read()


def element(s, i):
    """تگی که از i شروع شده، تا بسته شدن خودش"""
    t, d = re.match(r'<(\w+)', s[i:])[1], 0
    for m in re.finditer(rf'<(/?){t}\b[^>]*>', s[i:]):
        d += -1 if m[1] else 1
        if not d: return s[i:i + m.end()]
    raise ValueError('تگ بسته نشده')


def styles(s):
    """استایل خود کتاب، بدون فونت"""
    return re.sub(r'@font-face\s*\{[^}]*\}', '', '\n'.join(re.findall(r'<style[^>]*>(.*?)</style>', s, re.S))).replace('Alibaba', 'Estedad')


def make(i, read):
    c = B[i]; s = re.sub(r'<!--iq-->.*?<!--/iq-->', '', read(c['src']), flags=re.S)  # «خودت رو بسنج» را پوستهٔ مشترک می‌گذارد، نه این (inquiz.py)
    book = json.JSONDecoder().raw_decode(s, s.index('window.BOOK=') + 12)[0]
    heads = list(re.finditer(rf'<section class="{c["sec"]}" id="([^"]+)">', s))
    secs = {m[1]: element(s, m.start()) for m in heads}
    css, js = (URO_CSS() if i == 'uro-sum' else styles(s)), ''
    if c.get('day'):
        u = URO_CSS(); css += '\n@media screen{' + '\n'.join(re.findall(r'(?m)^html:not\(\[data-theme="dark"\]\) \.rw .*$', u)) + '}\n' + DAY
    chs = []
    for ch in book:  # هر فصل: همان بخشی که خود کتاب در فهرستش «جمع‌بندی» نامیده
        k = [t['id'] for t in ch['topics'] if t['id'] in secs]
        if not k: continue
        assert len(k) == 1, (ch['id'], k)
        chs.append((int(re.search(r'\d+', ch['id'])[0]), ch['t'], k[0], secs.pop(k[0])))
    assert chs and not secs, ('جمع‌بندیِ بی‌صاحب', list(secs))
    if c.get('quiz'):  # حالت تصمیم‌گیری جراحی، با همان کد و همان کیس‌ها
        js = re.search(r"<script>(\(function\(\)\{\s*document\.querySelectorAll\('script\.sumq'\).*?)</script>", s, re.S)[1].replace("'sumMode-'", f"'{i}-mode-'")
        q = {re.search('data-root="([^"]+)"', x)[1]: x for x in re.findall(r'<script class="sumq".*?</script>', s, re.S)}
        assert set(q) == {x[2] for x in chs}
        qs = ''.join(q[x[2]] for x in chs)
    arts, cards = [], []
    for j, (n, t, sid, b) in enumerate(chs):
        a, e = PAL[j % len(PAL)]
        b = re.sub(r'<div class="sft ui">.*?</div>', '', b, flags=re.S)
        b = re.sub(r'\s*<a class="sgo in"[^>]*>.*?</a>', '', b, flags=re.S)
        b = re.sub(r'(<div class="sumhero"[^>]*><b>)[۰-۹]+ — ', r'\1', b)
        parts = re.findall(r'<div class="ss"[^>]*>', b)
        if 'snv' not in b:  # فهرست بخش‌ها، مثل بقیهٔ جمع‌بندی‌ها
            nav = []; k = 0
            def tag(m):
                nonlocal k; k += 1; o = m[0]; x = re.search(r'\bid="([^"]+)"', o); x = x[1] if x else f'{sid}-n{k}'
                if ' id="' not in o: o = o[:-1] + f' id="{x}">'
                tt = element(b, b.index('<span class="tt">', m.start())); col = re.search(r'--c:\s*([^;"]+)', o)
                nav.append(f'<a href="#{x}" style="--c:{col[1] if col else "#7c6cf0"}">{tt[17:-7]}</a>'); return o
            nb = re.sub(r'<div class="ss"[^>]*>', tag, b); hero = element(nb, re.search('<div class="sumhero"', nb).start())
            b = nb.replace(hero, hero + '<nav class="k-nav">' + ''.join(nav) + '</nav>', 1)
        for x in re.findall(r'<a [^>]*href="#([^"]+)"', b): assert f'id="{x}"' in b, (sid, 'لینک بی‌مقصد', x)
        pn = ''.join(f'<button type="button" data-go="{o[0]}">فصل {w}: {o[1]}</button>' for w, o in (('قبل', chs[j - 1] if j else None), ('بعد', chs[j + 1] if j + 1 < len(chs) else None)) if o)
        arts.append(f'<article class="{c["wrap"][1]}" id="k{n}" hidden>{b}<div class="k-pn">{pn}</div></article>')
        cards.append(f'<button type="button" class="k-cc" data-go="{n}" style="--h1:{a};--h2:{e}"><i>{fa(n)}</i><b>{t}</b><small>{fa(len(parts))} بخش</small></button>')
    font = open(os.path.join(lock.ROOT, 'fonts.css'), encoding='utf8').read()
    out = ('<!DOCTYPE html>\n<html lang="fa" dir="rtl" data-theme="dark"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>' + c['title'] + '</title><style>' + font + '</style><style>' + css + '</style><style>' + SHELL + '</style></head>'
           '<body class="quiz-on k-in"><div class="k-bar"><button class="k-th" type="button">حالت روز</button><button class="k-hm" type="button" hidden>فهرست</button></div>'
           f'<section id="k-home"><header class="k-hero"><span>برگرفته از کتاب {c["frm"]}</span><div role="heading" aria-level="1">{c["title"]}</div><p>جمع‌بندی هر {fa(len(chs))} فصل کتاب، بدون تغییر متن.</p></header><div class="k-toc">{"".join(cards)}</div></section>'
           f'<main class="{c["wrap"][0]} k-main" hidden>{"".join(arts)}</main>' + (qs if js else '') + (f'<script>{js}</script>' if js else '') + '<script>' + APP.replace('%ID%', i) + '</script></body></html>')
    return out, len(chs), [x[3] for x in chs]


def rules(css):
    """[(سرآغاز, بدنه یا None)] در سطح اول؛ None یعنی دستور بدون آکولاد"""
    css = re.sub(r'/\*.*?\*/', '', css, flags=re.S); o = []; i = 0
    while i < len(css):
        m = re.compile(r'[{;]').search(css, i)
        if not m: break
        h = css[i:m.start()].strip()
        if m[0] == ';': o.append((h, None)); i = m.end(); continue
        d, k = 1, m.end()
        while d:
            q = re.compile(r'[{}]').search(css, k); d += 1 if q[0] == '{' else -1; k = q.end()
        o.append((h, css[m.end():k - 1])); i = k
    return o


def split(s):
    o, d, c = [], 0, ''
    for x in s:
        d += x in '([' ; d -= x in ')]'
        if x == ',' and not d: o.append(c.strip()); c = ''
        else: c += x
    return [*o, c.strip()]


def scope(css, cls, inside):
    """دو استایل را از هم جدا نگه می‌دارد، بدون عوض کردن وزن سلکتورها. inside: فقط داخل cls؛ وگرنه همه‌جا جز داخل cls"""
    root = re.compile(r'^(:root|html(?:[.:\[][^\s>]*)?)(?=\s|$)')
    def one(s):
        if not inside:
            if re.fullmatch(r'(:root|html|body)([.:\[][^\s>]*)?', s): return s
            m = re.search(r'::?(?:before|after|first-letter|first-line)$|::[\w-]+(?:\([^)]*\))?$', s); k = m.start() if m else len(s)
            return s[:k] + ('*' if not s[:k] or s[k - 1] in ' >+~' else '') + f':where(:not(.{cls},.{cls} *))' + s[k:]
        m = root.match(s); h = m[1] if m else ''; t = s[len(h):].strip()
        h = '' if h in (':root', 'html') else h + ' '
        if t in ('', 'body'): return f'{h}.{cls}'
        if t.startswith('body '): t = t[5:]
        return f'{h}:where(.{cls}) {t}'
    out = []
    for h, b in rules(css):
        if b is None or h.startswith(('@font-face', '@keyframes', '@-webkit-keyframes', '@page')):
            if not (inside and h.startswith('@font-face')): out.append(h + (';' if b is None else '{' + b + '}'))
        elif h.startswith('@'): out.append(h + '{' + scope(b, cls, inside) + '}')
        else:
            if inside:
                hs = [x for x in split(h) if x not in ('main', 'html', '#home')]
                if any(x in ('body', ':root') or root.fullmatch(x) for x in hs): b = ';'.join(x for x in b.split(';') if not re.match(r'\s*(background|overflow|scroll|margin|-webkit-text)', x))
                if not hs or not b.strip(): continue
            else: hs = split(h)
            out.append(','.join(map(one, hs)) + '{' + b + '}')
    return '\n'.join(out)


def plus(i, h):
    """صفحهٔ خام کتاب i ← همان با فصل‌های کتاب دوم (PLUS)"""
    import shutil, sums
    c = PLUS[i]; t = tempfile.mkdtemp(); sums.load(lock.ROOT, c['id'], t); sums.build(t, sums.numbered(lock.ROOT, c['id']))
    A = sumshell.raw(h, i); X = sumshell.raw(open(t + '/out.html', encoding='utf8').read(), c['id']); shutil.rmtree(t); art = {}; ch = {}
    for d, k in ((A, 0), (X, c['shift'])):
        for q in d['ch']:
            n = q['n'] + k; x = sumshell.element(d['arts'], d['arts'].rindex('<article', 0, d['arts'].index(f'id="{d["p"]}{q["n"]}"')))
            if k: x = x.replace(f'<article id="{d["p"]}{q["n"]}"', f'<article class="{c["cls"]}" id="{A["p"]}{n}"', 1); assert f'id="{A["p"]}{n}"' in x
            assert n not in ch; ch[n] = dict(q, n=n); art[n] = x
    ids = [z for x in art.values() for z in re.findall(r'\bid="([^"]+)"', x)]; assert len(ids) == len(set(ids)), 'شناسهٔ تکراری'
    O = c['order']; assert sorted(O) == sorted(ch), (O, sorted(ch))
    for j, n in enumerate(O):
        q, x = ch[n], art[n]; q['l'] = fa(j + 1)
        x, k = re.subn(r'<span>فصل [۰-۹]+</span>(?=</div><div class="sx-hh")', f'<span>فصل {q["l"]}</span>', x); assert k == 1, n
        p = ''.join(f'<button type="button" data-go="{o}">فصل {w}: {ch[o]["t"]}</button>' for w, o in (('قبل', O[j - 1] if j else 0), ('بعد', O[j + 1] if j + 1 < len(O) else 0)) if o)
        art[n], k = re.subn(r'(<div class="(?:k-)?pn">).*?</div>', lambda m: m[1] + p + '</div>', x, flags=re.S); assert k == 1, n
    A['css'] = scope(A['css'], c['cls'], False) + '\n' + scope(X['css'], c['cls'], True)
    A['arts'] = '\n'.join(art[n] for n in O); A['ch'] = [ch[n] for n in O]; A['sub'] = f'{fa(len(O))} فصل · برگرفته از {c["frm"]}'
    # هایلایت‌ها و جای مطالعه‌ای که روی کتاب جدای قبلی مانده، یک بار به همین‌جا می‌آید (کلیدهای قبلی پاک نمی‌شوند)
    A['extra'] += X['extra'] + ("<script>(function(){try{var L=localStorage,A='%s',B='%s',F=B+'-from-'+A,d=0;if(L.getItem(F))return;[%s].forEach(function(n){['-p','-y',':hl:'].forEach(function(k){"
        "var v=L.getItem(A+k+n),t=B+k+(n+%d);if(v!=null&&L.getItem(t)==null){L.setItem(t,v);d=1}})});if(d)L.setItem(F,'1')}catch(e){}})()</script>" % (c['id'], i, ','.join(str(q['n']) for q in X['ch']), c['shift']))
    keep = json.dumps({k: A[k] for k in ('id', 'p', 'cls', 'mcls', 'ch', 'sub')}, ensure_ascii=False).replace('</', '<\\/')
    return f'<style id="sx-book">{A["css"]}</style><!--sx:arts-->{A["arts"]}<!--/sx:arts--><!--sx:extra-->{A["extra"]}<!--/sx:extra--><script id="sx-src" type="application/json">{keep}</script>', len(O)


def main(a):
    if a and a[0] in ('-h', '--help'): sys.exit(__doc__)
    out = None
    if a and a[0] == '-o': out, a = a[1], a[2:]
    d = lock.load(); prv, cat = lock.hidden(d, os.environ['REF_PIN']); pub = lock.unb64(cat['s'])
    get = lambda i: next((b for b in d['books'] if b['id'] == i), None)
    priv = lambda i: next((b for b in cat['books'] if b['id'] == i), None)
    look = lambda i: (pub, get(i)) if get(i) else (prv, priv(i))
    cache = {}
    def read(i):
        if i not in cache: cache[i] = lock.read_book(*look(i)).decode()
        return cache[i]
    for i in a or B:
        c = B[i]; h, n, _ = make(i, read)
        if i in PLUS: h, n = plus(i, h)
        h = sumshell.dress(h, i, c['title'], c['color'], sumshell.quizzes(i)); path = i.replace('-sum', '-summary') + '.html'
        if out: open(os.path.join(out, i + '.html'), 'w', encoding='utf8').write(h); print(i, n, 'فصل', len(h) // 1024, 'KB'); continue
        old = look(i)[1]; hid = not get(i) and (priv(i) or not get(c['src'])); k, lst = (prv, cat['books']) if hid else (pub, d['books'])
        if old and lock.read_book(k, old) == h.encode(): print(i, 'همان قبلی است'); continue
        with tempfile.TemporaryDirectory() as t:
            f = os.path.join(t, path); open(f, 'w', encoding='utf8').write(h)
            lock.upsert(lst, {'id': i, 'title': c['title'], 'sub': f'هر {fa(n)} فصل', 'shelf': 'درسنامه و تست', 'color': c['color'], 'icon': c['icon'], 'path': path, 'enc': 2 if hid else 1, **({} if old else {'file': 'h-' + os.urandom(6).hex() + '.bin' if hid else i + '.bin'})})
            lock.write_book(k, lock.prepare(f, path), look(i)[1])
        if hid: lock.put_hidden(d, prv, cat)
        lock.save(d); print(i, n, 'فصل ساخته شد')
    if not out: import inquiz; inquiz.main(list(a) or list(B))  # همان سؤال‌ها داخل جمع‌بندیِ خود کتاب


if __name__ == '__main__': main(sys.argv[1:])
