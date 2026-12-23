#!/usr/bin/env python3
"""کتاب «جراحی لارنس» را با ابزارهای نورولوژی می‌سازد.
  python3 tools/lawrence/build.py surgery.html neuro.html out.html
ورودی اول نسخهٔ قدیمی کتاب است (v6؛ قبل از این کار). متن کتاب و ترتیب جدول/بند/کادرها عوض نمی‌شود، فقط دورشان ظرف .blk / .tests / .qgrid می‌آید."""
import os, re, sys
from html.parser import HTMLParser
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from engine import engine, between
src, ref, dst = sys.argv[1:4]
g = open(src, encoding='utf8').read(); n = open(ref, encoding='utf8').read()

def block(s, tag, start):   # (attrs start, content start, content end, after)
    i = s.index(start); a = s.index('>', i) + 1; e = s.index('</%s>' % tag, a); return i, a, e, e + len(tag) + 3
def script_of(s, start):    # the <script> whose text starts with ...
    i = s.index(start); a = s.rindex('>', 0, i + 1) if s[i] == '>' else i; e = s.index('</script>', i); return i, e
nstyle = [m for m in re.finditer(r'<style([^>]*)>(.*?)</style>', n, re.S)]
nscript = [m for m in re.finditer(r'<script([^>]*)>(.*?)</script>', n, re.S)]
gscript = [m for m in re.finditer(r'<script(?![^>]*sumq)([^>]*)>(.*?)</script>', g, re.S)]
def pick(L, key):
    r = [m.group(2) for m in L if key in m.group(2)[:600]]; assert len(r) == 1, (key, len(r)); return r[0]
fonts = next(m.group(2) for m in nstyle if m.group(2).lstrip().startswith('@font-face'))
ncss = pick(nstyle, '/* ---------- cover') if any('/* ---------- cover' in m.group(2)[:600] for m in nstyle) else next(m.group(2) for m in nstyle if '/* ---------- cover ---------- */' in m.group(2))
ncss9 = next(m.group(2) for m in nstyle if 'ابزارهای تازه (از کتاب عفونی)' in m.group(2))
lsfix = next(m.group(2) for m in nstyle if 'lsFix' in m.group(1))

# ================= CSS =================
gst = re.search(r'<style>(.*?)</style>', g, re.S); gcss = gst.group(1)
gcss = re.sub(r'@font-face\{.*?\}\n?', '', gcss, flags=re.S).replace('font-family:Alibaba,Vazirmatn,Tahoma', "font-family:'Estedad',Tahoma")
base = gcss[:gcss.index('/* ================= ابزارها')]
tools = gcss[gcss.index('/* ================= ابزارها'):gcss.index('/* ==== stage1 cards')]
stage1 = gcss[gcss.index('/* ==== stage1 cards'):]
base = re.sub(r'(?m)^(html\.day )?\.themebtn.*\n', '', base).replace('section.card>', 'section.card .blk>')
keep = between(tools, 'html{touch-action:manipulation}', '/* ---------- floating buttons')
keep = keep.replace('#drawer,#fc,#toast,#hlbar,#modal,.fab,.themebtn,#hlDot{font-size:16px}\n', '')
study = between(tools, '/* ---------- study modes', 'body.focus-on .fx{')
eng = engine(next(m.group(2) for m in nscript if "P='neuro-book:v1:', $=function" in m.group(2)), next(m.group(2) for m in gscript if "P='lawrence-2025:v1:', $=function" in m.group(2)))
unit = re.search(r"var UNIT='([^']+)'", eng).group(1)
study = re.sub(r'(?m)^body\.focus-on main.*$', lambda m: 'body.focus-on main .topic :is(' + ','.join(x for x in unit.split(',') if x != '.sumhero') + '),body.focus-on .sumhero{opacity:var(--fxo,.1)}', study)
assert unit in eng and '.blk>p' in study
figv = tools[tools.index('#figv{'):tools.index('@media print', tools.index('#figv{'))]
neon = between(tools, 'main li.bx{border-radius:8px}', '.themebtn{')
sec = lambda a, b: between(ncss, a, b)
nt = (sec('.tocl{', '/* ---------- chapter') + sec('/* ---------- floating buttons', '#score{') + sec('/* ---------- drawer', '/* =================== تم آتش')
      + '#themeBtn .flame{display:none}\nhtml[data-theme="fire"] #themeBtn :is(.sun,.moon){display:none}html[data-theme="fire"] #themeBtn .flame{display:block}\n'
      + 'html[data-theme="fire"] body::before{' + ncss.split('html[data-theme="fire"] body::before{')[1].split('}')[0] + '}\n'
      + 'body.focus-on .fx{opacity:1!important}\n' + sec('.pre{margin', '/* ---------- flashcards') + sec('/* ---------- flashcards', '/* ---------- figures (personal')
      + sec('/* ---------- tap highlighting', 'main .blk,main .tests') + ncss[ncss.index('#fsBtn,#wideBtn{top:'):ncss.index('main li.bx{border-radius')] + ncss[ncss.index('#fxDim{position'):] + ncss9)
nt = nt.replace('html.wide .page,html.wide .cv-in{max-width:none}\n', '').replace('html.wide .page{', 'html.wide .wrap{')
nt = '\n'.join(l for l in nt.split('\n') if not re.match(r'html\[data-theme="dark"\] [^{]*\{(background|color):#(2b3c66|2f4a8a)', l))
for a in ('--cm', '--cs', '--cd', '--c2', '--c'):
    nt = re.sub(re.escape(a) + r'(?![\w-])', {'--cm': '--ucm', '--cs': '--ucs', '--cd': '--ucd', '--c2': '--uc2', '--c': '--uc'}[a], nt)
nt = nt.replace('.mkh::after', '.mkh::after')
lux = open(os.path.join(HERE, 'lux.css'), encoding='utf8').read()
LS = os.path.join(HERE, '..', 'landscape')
col = open(os.path.join(LS, 'col.css'), encoding='utf8').read().replace('var(--c2)', 'var(--uc2)').replace('var(--cd)', 'var(--ucd)')
# جدول‌های داخل نوت، روی گوشی کارتی نمی‌شوند
stage1, lux = (x.replace('main table', 'main table:not(.unote *)') for x in (stage1, lux))
css = '<style>' + fonts + '</style>\n<style>' + base + keep + study + stage1 + '</style>\n<style id="tools">\n' + nt + figv + neon + '</style>\n<style id="lux">\n' + lux + '</style>\n<style id="lsFix">' + lsfix + '</style>\n<style id="colFix">\n' + col + '</style>'

# ================= ساختار: ظرف‌ها =================
VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr'}
class Kids(HTMLParser):
    """جای بچه‌های مستقیم هر section.card.topic در متن خام"""
    def __init__(s, text):
        super().__init__(convert_charrefs=False); s.off = [0]
        for m in re.finditer('\n', text): s.off.append(m.end())
        s.depth = 0; s.sec = None; s.out = []; s.text = text; s.feed(text); s.close()
    def pos(s): l, c = s.getpos(); return s.off[l - 1] + c
    def handle_starttag(s, t, a):
        if t in VOID: return
        d = dict(a); cl = (d.get('class') or '').split()
        if s.sec is None:
            if t == 'section' and 'card' in cl and 'topic' in cl: s.sec = {'id': d['id'], 'k': []}; s.base = s.depth
        elif s.depth == s.base + 1: s.sec['k'].append([t, cl, s.pos(), None])
        s.depth += 1
    def handle_startendtag(s, t, a): pass
    def handle_endtag(s, t):
        if t in VOID: return
        s.depth -= 1
        if s.sec is not None:
            if s.depth == s.base: s.sec['end'] = s.pos(); s.out.append(s.sec); s.sec = None
            elif s.depth == s.base + 1: s.sec['k'][-1][3] = s.text.index('>', s.pos()) + 1
b0 = g.index('<main'); b1 = g.rindex('</main>')
body = g[b0:b1]
# عکس‌ها تنبل
imgs = 0
def lazy(m):
    global imgs
    w = re.search(r' width="(\d+)" height="(\d+)"', m.group(0))
    if not w: return m.group(0)
    imgs += 1   # تا رسیدن عکس، یک جای خالی هم‌اندازه می‌نشیند و صفحه نمی‌پرد
    return m.group(0).replace(' src="', ' src="data:image/svg+xml,%%3Csvg xmlns=\'http://www.w3.org/2000/svg\' width=\'%s\' height=\'%s\'/%%3E" data-src="' % w.groups(), 1)
body = re.sub(r'<img\b[^>]*>', lazy, body); assert imgs == 28, imgs
# دادهٔ base64 برای پیدا کردن جاها مزاحم است
blobs = []
def stash(m): blobs.append(m.group(0)); return 'data:@%d@' % (len(blobs) - 1)
body = re.sub(r'data:image/[a-z+]+;base64,[A-Za-z0-9+/=]+', stash, body)
K = Kids(body); ins = []
assert len(K.out) == 217, len(K.out)
for S in K.out:
    k = S['k']; assert k[0][0] == 'h2' and all(x[3] for x in k), S['id']
    i = 1
    while i < len(k):
        t = 'q' in k[i][1] or 'tests-h' in k[i][1]; j = i
        while j < len(k) and ('q' in k[j][1] or 'tests-h' in k[j][1]) == t and not (t and j > i and 'tests-h' in k[j][1]): j += 1
        if not t: ins += [(k[i][2], 1, '<div class="blk">'), (k[j - 1][3], 0, '</div>')]
        else:
            q = [x for x in k[i:j] if 'q' in x[1]]
            ins += [(k[i][2], 1, '<div class="tests">'), (k[j - 1][3], 0, '</div>')]
            if q: ins += [(q[0][2], 2, '<div class="qgrid">'), (q[-1][3], -1, '</div>')]
        i = j
ins.sort(key=lambda x: (x[0], x[1])); out = []; p = 0
for at, _, t in ins: out.append(body[p:at]); out.append(t); p = at
body = ''.join(out) + body[p:]
# لینک «درسنامه» زیر هر بخش جمع‌بندی (ui است: جزو متن هایلایت حساب نمی‌شود)
MAP = {'c8': [[1], [2], [3], [4], [5], [6], [7, 8], [9], [10], [11, 12], [13, 14], [15]],
       'c12': [[1, 2], [3, 4], [5, 6], [7, 8], [9], [10, 11], [12], [13, 16], [14, 15], [17, 18, 19], [20], [21], [22, 23]]}
FA = lambda x: str(x).translate(str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹'))
nss = 0
def sumlinks(m):
    global nss
    w = m.group(0); cid = re.search(r'id="(c\d+)-', w).group(1); parts = re.split(r'(?=<div class="ss"[ >])', w); r = [parts[0]]
    for x, p_ in enumerate(parts[1:]):
        t = MAP[cid][x] if cid in MAP else [x + 1]; nss += 1
        for y in t: assert 'id="%s-s%d"' % (cid, y) in body, (cid, y)
        a = ''.join('<a class="sgo" href="#%s-s%d">%s</a>' % (cid, y, 'درسنامهٔ این بخش' if len(t) == 1 else 'درسنامهٔ بخش ' + FA(y)) for y in t)
        j = p_.index('<div class="static">'); assert p_.count('<div class="static">') == 1
        d = 0
        for q in re.finditer(r'<div\b|</div>', p_[j:]):
            d += 1 if q.group(0) != '</div>' else -1
            if d == 0: e = j + q.end(); break
        r.append(p_[:e] + '<div class="sft ui">' + a + '</div>' + p_[e:])
    return ''.join(r)
body = re.sub(r'<section\b[^>]*class="[^"]*sumwrap.*?</section>', sumlinks, body, flags=re.S)
assert nss == 165, nss
# فهرست بازشوی اول کتاب؛ فهرست قبلی پنهان می‌ماند چون شمارش هایلایت‌ها از رویش رد می‌شود
assert body.count('<nav class="booktoc">') == 1
nch = body.count('<article class="chapter"')
body = body.replace('<nav class="booktoc">', '<section class="toc-sec ui" id="toc"><h2 class="sec-h">فهرست فصل‌ها<small>روی هر فصل بزن تا مباحثش باز شود</small></h2><div class="tocl" id="tocl"></div></section><nav class="booktoc" hidden>')
body = re.sub(r'data:@(\d+)@', lambda m: blobs[int(m.group(1))], body)

# ================= دکمه‌ها و کشو: از نورولوژی =================
i = n.rindex('</main>') + 7; chrome = n[i:n.index('<script>window.BOOK', i)]
chrome = chrome.replace('<div class="dr-top"><b>نورولوژی</b>', '<div class="dr-top"><b>جراحی لارنس</b>').replace('مباحث و عنوان‌ها', 'بخش‌ها و عنوان‌ها')
assert 'جراحی لارنس' in chrome and 'نورولوژی' not in chrome
fsb = re.findall(r'<button[^>]*id="(?:fsBtn|wideBtn)".*?</button>', n, re.S); fxd = re.search(r'<div[^>]*id="fxDim".*?</div>', n, re.S).group(0)
assert len(fsb) == 2
if 'id="fsBtn"' not in chrome: chrome += ''.join(fsb)
if 'id="fxDim"' not in chrome: chrome += fxd
js = {}
js['book'] = next(m.group(2) for m in gscript if m.group(2).startswith('window.BOOK='))
js['sum'] = next(m.group(2) for m in gscript if "querySelectorAll('script.sumq')" in m.group(2))
P = lambda s: s.replace('neuro-book:v1:', 'lawrence-2025:v1:')
js['cv'] = P(next(m.group(2) for m in nscript if 'smooth scrolling: off-screen' in m.group(2)[:200])).replace("k=T[i].querySelectorAll('p,li,tr,h2,h3,h4')", "k=T[i].querySelectorAll('p,li,tr,h2,h3,h4,.st,.damrow,.node')")
js['eng'] = eng
js['fs'] = next(m.group(2) for m in nscript if "fb=document.getElementById('fsBtn')" in m.group(2)[:200]).replace("'oll-wide'", "'wide'")
js['fx'] = P(next(m.group(2) for m in nscript if "box=$('fxDim')" in m.group(2)[:400])).replace("K='oll-fx-dim'", "K='fx-dim'")
js['kb'] = next(m.group(2) for m in nscript if m.group(2).startswith('(function(){function k(){var a=document.activeElement'))
js['turn'] = next(m.group(2) for m in nscript if 'keep reading place when the screen turns' in m.group(2)[:200])
c = open(os.path.join(LS, 'col.js'), encoding='utf8').read()
def r1(a, b):
    global c
    assert c.count(a) == 1, (a, c.count(a)); c = c.replace(a, b)
r1("NOA='h2,h3,h4'", "NOA='h2,h3,h4,.sub2'")
r1("ATOM='.fig,.pre,.dam,.note,.tw,.tw-pair,.algo,table,figure,.ckp,.unote,h3,h4,p.ref'", "ATOM='.pre,.damrow,.box,.case,.warnline,.chips,.tl,.sumgrp,.tw,.algo,.split,.cards,.flow,table,figure,.ckp,.unote,h3,h4,.sub2,li'")
r1("SOFT='.tw,.tw-pair,table,.flow,.algo,.fig,.dam,.note'", "SOFT='.tw,table,.flow,.algo,.bookfig,.damrow,.box,.case,.warnline,.chips'")
r1("fig=c.matches('.fig')", "fig=c.matches('.bookfig')")
r1("'main .sumtop a[href^=\"#\"]'", "'main .sumwrap a[href^=\"#\"]'"); r1("a.closest('.sumtop')", "a.closest('.sumwrap')")
# کادری که در نصفِ عرض از یک صفحه بلندتر می‌شود تمام‌عرض می‌نشیند، تا لازم نباشد برای ستون چپ بالا برگردد
r1("x=b.querySelectorAll('.cbh,.cb1');for(i=0;i<x.length;i++)x[i].classList.remove('cbh','cb1')}", "x=b.querySelectorAll('.cbh,.cb1,.cbw');for(i=0;i<x.length;i++)x[i].classList.remove('cbh','cb1','cbw')}")
r1("bs.width=cw+'px';\n", "bs.width=cw+'px';\n      [].forEach.call(b.children,function(k){if(k.matches('.box,.damrow,.case,.warnline,.chips,.tl,.sumgrp,.bookfig,.pre')&&k.getBoundingClientRect().height>H*0.72)k.classList.add('cbw')});\n")
js['col'] = c
for k_, v in js.items(): assert '</script' not in v, k_
head = g[:gst.start()] + css
mid = g[gst.end():b0]
mid = re.sub(r'<script>try\{.*?</script>', '', mid, flags=re.S)
boot = '<script>try{var R=document.documentElement,t=JSON.parse(localStorage.getItem("lawrence-2025:v1:theme"))||(localStorage.getItem("theme")==="day"?"light":"dark");R.setAttribute("data-theme",t);if(t==="light")R.classList.add("day");if(localStorage.getItem("wide")==="1")R.classList.add("wide")}catch(e){}</script>'
mid = mid.replace('</head>', boot + '\n</head>'); assert boot in mid
o = head + mid + body + '</main>' + chrome + ''.join('<script%s>%s</script>\n' % (' id="colFixJs"' if k_ == 'col' else '', js[k_]) for k_ in ('book', 'sum', 'cv', 'eng', 'fs', 'fx', 'kb', 'turn', 'col')) + '</body></html>\n'
open(dst, 'w', encoding='utf8').write(o); print('ok', len(g), '->', len(o), 'chapters', nch, 'figures', imgs)
