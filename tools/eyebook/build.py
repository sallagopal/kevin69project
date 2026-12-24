#!/usr/bin/env python3
"""«کتاب تست تکمیلی چشم‌پزشکی» را با ابزارهای نورولوژی می‌سازد.
  python3 tools/eyebook/build.py ophthalmology-v6.html neuro.html out.html
ورودی اول نسخهٔ قدیمی کتاب است (v6؛ قبل از این کار، در تاریخچهٔ گیت). متن کتاب و ترتیب جدول/بند/کادرها عوض نمی‌شود، فقط دورشان ظرف .blk / .tests / .qgrid می‌آید."""
import base64, io, os, re, sys
from html.parser import HTMLParser
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from engine import engine, between, P as PX
src, ref, dst = sys.argv[1:4]
g = open(src, encoding='utf8').read(); n = open(ref, encoding='utf8').read()
RD = lambda *p: open(os.path.join(HERE, *p), encoding='utf8').read()
nstyle = list(re.finditer(r'<style([^>]*)>(.*?)</style>', n, re.S))
nscript = list(re.finditer(r'<script([^>]*)>(.*?)</script>', n, re.S))
gscript = list(re.finditer(r'<script([^>]*)>(.*?)</script>', g, re.S))
fonts = next(m.group(2) for m in nstyle if m.group(2).lstrip().startswith('@font-face'))
ncss = next(m.group(2) for m in nstyle if '/* ---------- cover ---------- */' in m.group(2))
ncss9 = next(m.group(2) for m in nstyle if 'ابزارهای تازه (از کتاب عفونی)' in m.group(2))
lsfix = next(m.group(2) for m in nstyle if 'lsFix' in m.group(1))

# ================= CSS =================
gst = re.search(r'<style>(.*?)</style>', g, re.S); gcss = gst.group(1)
gcss = re.sub(r'@font-face\{.*?\}\n?', '', gcss, flags=re.S).replace('font-family:Alibaba,Vazirmatn,Tahoma', "font-family:'Estedad',Tahoma")
assert 'Alibaba' not in gcss
# اسکرول نرمِ مرورگر برگشتن به جای مطالعه را خراب می‌کند (نسخهٔ قدیمی پایین‌تر خاموشش می‌کرد)
assert gcss.count('html{scroll-behavior:smooth;') == 1; gcss = gcss.replace('html{scroll-behavior:smooth;', 'html{scroll-behavior:auto;')
base = gcss[:gcss.index('/* ================= ابزارها')]
tools = gcss[gcss.index('/* ================= ابزارها'):gcss.index('/* ==== stage1 cards')]
stage1 = gcss[gcss.index('/* ==== stage1 cards'):]
base = re.sub(r'(?m)^(html\.day )?\.themebtn.*\n', '', base)
# فقط لیست و بندِ متن: h2 هنوز بچهٔ مستقیم section است
kid = lambda s: re.sub(r'section\.card>(ul|ol|p)', r'section.card .blk>\1', s)
base, stage1 = kid(base), kid(stage1)
for x in ('#fsBtn{display:none!important}\n', '#wideBtn{right:60px!important}\n'):
    assert stage1.count(x) == 1, x; stage1 = stage1.replace(x, '')
keep = between(tools, 'html{touch-action:manipulation}', '/* ---------- floating buttons')
keep = keep.replace('#drawer,#fc,#toast,#hlbar,#modal,.fab,.themebtn,#hlDot{font-size:16px}\n', '')
study = between(tools, '/* ---------- study modes', 'body.focus-on .fx{')
eng = engine(next(m.group(2) for m in nscript if "P='neuro-book:v1:', $=function" in m.group(2)), next(m.group(2) for m in gscript if "P='%s', $=function" % PX in m.group(2)))
unit = re.search(r"var UNIT='([^']+)'", eng).group(1)
study, k = re.subn(r'(?m)^body\.focus-on main.*$', lambda m: 'body.focus-on main .topic :is(' + ','.join(x for x in unit.split(',') if x != '.sumhero') + '),body.focus-on .sumhero{opacity:var(--fxo,.1)}', study)
assert k == 1 and '.blk>p' in study and '.hcard>p' in study
figv = tools[tools.index('#figv{'):tools.index('@media print', tools.index('#figv{'))]
neon = between(tools, 'main li.bx{border-radius:8px}', '.themebtn{')
sec = lambda a, b: between(ncss, a, b)
nt = (sec('.tocl{', '/* ---------- chapter') + sec('/* ---------- floating buttons', '#score{') + sec('/* ---------- drawer', '@media(max-width:859px){\n  html{--fs')
      + 'body.focus-on .fx{opacity:1!important}\n' + sec('.pre{margin', '/* ---------- flashcards') + sec('/* ---------- flashcards', '/* ---------- figures (personal')
      + sec('/* ---------- tap highlighting', 'main .blk,main .tests') + ncss[ncss.index('#fsBtn,#wideBtn{top:'):ncss.index('main li.bx{border-radius')] + ncss[ncss.index('#fxDim{position'):] + ncss9)
nt = nt.replace('html.wide .page,html.wide .cv-in{max-width:none}\n', '').replace('html.wide .page{', 'html.wide .wrap{')
nt = '\n'.join(l for l in nt.split('\n') if not re.match(r'html\[data-theme="dark"\] [^{]*\{(background|color):#(2b3c66|2f4a8a)', l))
for a in ('--cm', '--cs', '--cd', '--c2', '--c'):
    nt = re.sub(re.escape(a) + r'(?![\w-])', {'--cm': '--ucm', '--cs': '--ucs', '--cd': '--ucd', '--c2': '--uc2', '--c': '--uc'}[a], nt)
# پوسته: همان پوستهٔ جراحی با رنگ نیلی‌بنفش همین کتاب به‌جای زرشکی، بعد فرق‌های این کتاب (eye.css)
lux = RD('..', 'lawrence', 'lux.css')
def lx(a, b, k=1):
    global lux
    assert lux.count(a) == k, (a, lux.count(a)); lux = lux.replace(a, b)
lx('--wine:#7c1a2b; --wine2:#4e0f1b; --winek:#f0a9b5; --thb:#2b171c; --thk:#f3d5da;', '--wine:#3a4a94; --wine2:#262457; --winek:#b9c1f5; --thb:#1c1f33; --thk:#d9def8;')
lx('--ucd:#efb9c2;', '--ucd:#c3caf7;')
lx('--ucd:#8e1a2d; --sky:#c9ad7c; --winek:#8e1a2d; --thb:#4a1522; --thk:#fbeef0;', '--ucd:#3f3f9c; --sky:#c9ad7c; --winek:#3f3f9c; --thb:#2b2f5c; --thk:#eef0fc;')
lx('color:#f0dcd6', 'color:#dfe3f8', 2); lx('color:#5a1020', 'color:#2b2f6b'); lx('#b8293f', '#7c6cf0')
lux += RD('eye.css')
assert 'data-theme="fire"' not in n + lux, 'تم آتش حذف شده؛ tools/neuro-model/nofire.py'
col = RD('..', 'landscape', 'col.css').replace('var(--c2)', 'var(--uc2)').replace('var(--cd)', 'var(--ucd)')
a = '.blk:not(.sb)>h3,.blk:not(.sb)>.cbh{'; assert col.count(a) == 1
col = col.replace(a, '.blk:not(.sb)>h3,.blk:not(.sb) .cbh{')
# جدول‌های داخل نوت و جدول‌های «keep» روی گوشی کارتی نمی‌شوند
stage1 = stage1.replace('main table:not(.keep)', 'main table:not(.keep):not(.unote *)')
lux = lux.replace('main table', 'main table:not(.keep):not(.unote *)')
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
            if t == 'section' and 'card' in cl and 'topic' in cl: s.sec = {'id': d['id'], 'dup': 'dupsec' in cl, 'k': []}; s.base = s.depth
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
# عکس‌ها تنبل: تا رسیدن عکس، یک جای خالی هم‌اندازه می‌نشیند و صفحه نمی‌پرد
imgs = 0
def lazy(m):
    global imgs
    d = re.search(r' src="data:image/[a-z+]+;base64,([^"]+)"', m.group(0))
    w = Image.open(io.BytesIO(base64.b64decode(d.group(1)))).size
    imgs += 1
    return m.group(0).replace(' src="', ' src="data:image/svg+xml,%%3Csvg xmlns=\'http://www.w3.org/2000/svg\' width=\'%d\' height=\'%d\'/%%3E" data-src="' % w, 1)
i = body.index('</figure>')          # جلد همیشه حاضر است
body = body[:i] + re.sub(r'<img\b[^>]*>', lazy, body[i:]); assert imgs == 151, imgs
# دادهٔ base64 برای پیدا کردن جاها مزاحم است
blobs = []
def stash(m): blobs.append(m.group(0)); return 'data:@%d@' % (len(blobs) - 1)
body = re.sub(r'data:image/[a-z+]+;base64,[A-Za-z0-9+/=]+', stash, body)
K = Kids(body); ins = []
assert len(K.out) == 134, len(K.out)
for S in K.out:
    k = S['k']; assert k[0][0] == 'h2' and all(x[3] for x in k), S['id']
    if S['dup']: continue
    isq = lambda x: 'q' in x[1]
    i = 1
    while i < len(k):
        t = isq(k[i]); j = i
        # دکمهٔ «این بخش تموم شد» که بعد از تست‌ها آمده مال همان بخش است؛ تنها می‌ماند تا سرِ بلوک بعدی ننشیند
        if 'ckp' in k[i][1]: i += 1; continue
        while j < len(k) and isq(k[j]) == t and (t or 'ckp' not in k[j][1]): j += 1
        if not t and j < len(k) and 'ckp' in k[j][1]: j += 1
        if not t: ins += [(k[i][2], 1, '<div class="blk">'), (k[j - 1][3], 0, '</div>')]
        else: ins += [(k[i][2], 1, '<div class="tests"><div class="qgrid">'), (k[j - 1][3], 0, '</div></div>')]
        i = j
ins.sort(key=lambda x: (x[0], x[1])); out = []; p = 0
for at, _, t in ins: out.append(body[p:at]); out.append(t); p = at
body = ''.join(out) + body[p:]
# لینک «درسنامه» زیر هر بخش جمع‌بندی (ui است: جزو متن هایلایت حساب نمی‌شود)
MAP = {
 1: ['s1-h1', 's2-h1 s2-h2 s2-h3', 's2-h4', 's2-h5 s2-h6 s2-h7 s2-h8 s2-h9', 's3-h1 s3-h2 s3-h3', 's3-h4 s3-h5', 's3-h6 s3-h7 s3-h8 s3-h9', 's3-h10'],
 2: ['s1', 's2-h1 s2-h2 s2-h3', 's2-h4 s2-h5', 's3', 's4 s5'],
 3: ['s1', 's2', 's3-h1', 's3-h2 s3-h3 s3-h4'],
 4: ['s1', 's2-h1 s2-h2 s2-h3', 's2-h4 s2-h5', 's2-h6', 's3', 's4'],
 5: ['s2', 's3 s4-h1', 's4-h1', 's4-h2 s4-h3'],
 6: ['s1', 's2', 's3', 's4 s5', 's6 s7'],
 7: ['s2', 's3', 's4'],
 8: ['s2', 's3', 's4', 's5', 's6 s7'],
 9: ['s2', 's3 s4', 's5', 's6'],
 10: ['s1', 's2', 's3', 's4', 's5'],
 11: ['s1', 's2-h1', 's2-h2 s2-h3', 's2-h4 s2-h5', 's3'],
 12: ['s1', 's2'],
 13: ['s1', 's2-h1 s2-h2', 's2-h3 s2-h4', 's3'],
 14: ['s1', 's2', 's3', 's4 s5'],
 15: ['s1 s2', 's1', 's2'],
 16: ['s1 s2 s3', 's4', 's5 s6', 's7', 's8'],
 17: ['s1', 's2 s3'],
 18: ['s2 s3', 's4 s5 s6', 's7 s8', 's9 s10', 's11 s12 s13'],
 19: ['s2', 's3 s4', 's5 s6', 's7 s8 s10', 's9'],
 20: ['s2 s3', 's4', 's5 s6', 's7'],
 21: ['s1 s2', 's3', 's4 s5', 's6', 's7 s8 s9'],
}
plain = lambda x: re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', x)).strip()
def code(i):          # «۲-۱» یا «۳»: شمارهٔ همان بخش در خود کتاب
    if '-h' in i: return re.match(r'(.*?)\)', plain(re.search(r'<h3[^>]*id="%s"[^>]*>(.*?)</h3>' % i, body, re.S).group(1))).group(1)
    return plain(re.search(r'id="%s"[^>]*>\s*<h2>\s*<span class="n">(.*?)</span>' % i, body, re.S).group(1))
nss = 0
def sumlinks(m):
    global nss
    w = m.group(0); c = int(re.search(r'id="c(\d+)-', w).group(1)); parts = re.split(r'(?=<div class="ss"[ >])', w); r = [parts[0]]
    assert len(parts) - 1 == len(MAP[c]), (c, len(parts) - 1)
    for t, p_ in zip(MAP[c], parts[1:]):
        t = ['c%d-%s' % (c, x) for x in t.split()]; nss += 1
        a = ''.join('<a class="sgo" href="#%s">%s</a>' % (y, 'درسنامهٔ این بخش' if len(t) == 1 else ('درسنامهٔ ' if y == t[0] else '') + code(y)) for y in t)
        assert p_.count('<div class="static">') == 1; j = p_.index('<div class="static">'); d = 0
        for q in re.finditer(r'<div\b|</div>', p_[j:]):
            d += 1 if q.group(0) != '</div>' else -1
            if d == 0: e = j + q.end(); break
        r.append(p_[:e] + '<div class="sft ui">' + a + '</div>' + p_[e:])
    return ''.join(r)
body = re.sub(r'<section\b[^>]*class="[^"]*sumwrap.*?</section>', sumlinks, body, flags=re.S)
assert nss == 93, nss
# فهرست بازشوی اول کتاب؛ فهرست قبلی پنهان می‌ماند چون شمارش هایلایت‌ها از رویش رد می‌شود
assert body.count('<nav class="booktoc">') == 1
nch = body.count('<article class="chapter"')
body = body.replace('<nav class="booktoc">', '<section class="toc-sec ui" id="toc"><h2 class="sec-h">فهرست فصل‌ها<small>روی هر فصل بزن تا مباحثش باز شود</small></h2><div class="tocl" id="tocl"></div></section><nav class="booktoc" hidden>')
body = re.sub(r'data:@(\d+)@', lambda m: blobs[int(m.group(1))], body)

# ================= دکمه‌ها و کشو: از نورولوژی =================
i = n.rindex('</main>') + 7; chrome = n[i:n.index('<script>window.BOOK', i)]
chrome = chrome.replace('<div class="dr-top"><b>نورولوژی</b>', '<div class="dr-top"><b>تست تکمیلی چشم</b>').replace('مباحث و عنوان‌ها', 'بخش‌ها و عنوان‌ها')
assert 'تست تکمیلی چشم' in chrome and 'نورولوژی' not in chrome
fsb = re.findall(r'<button[^>]*id="(?:fsBtn|wideBtn)".*?</button>', n, re.S); fxd = re.search(r'<div[^>]*id="fxDim".*?</div>', n, re.S).group(0)
assert len(fsb) == 2
if 'id="fsBtn"' not in chrome: chrome += ''.join(fsb)
if 'id="fxDim"' not in chrome: chrome += fxd
js = {}
NS = lambda f: next(m.group(2) for m in nscript if f(m.group(2)))
PP = lambda s: s.replace('neuro-book:v1:', PX)
def one(s, a, b): assert s.count(a) == 1, (a, s.count(a)); return s.replace(a, b)
js['book'] = next(m.group(2) for m in gscript if m.group(2).startswith('window.BOOK='))
js['cv'] = one(PP(NS(lambda t: 'smooth scrolling: off-screen' in t[:200])), "k=T[i].querySelectorAll('p,li,tr,h2,h3,h4')", "k=T[i].querySelectorAll('p,li,tr,h2,h3,h4,.damrow,.node')")
js['eng'] = eng
js['fs'] = NS(lambda t: "fb=document.getElementById('fsBtn')" in t[:200]).replace("'oll-wide'", "'wide'")
js['fx'] = PP(NS(lambda t: "box=$('fxDim')" in t[:400])).replace("K='oll-fx-dim'", "K='fx-dim'")
js['kb'] = NS(lambda t: t.startswith('(function(){function k(){var a=document.activeElement'))
js['turn'] = NS(lambda t: 'keep reading place when the screen turns' in t[:200])
c = RD('..', 'landscape', 'col.js')
def r1(a, b): 
    global c
    c = one(c, a, b)
r1("NOA='h2,h3,h4'", "NOA='h2,h3,h4,.sub2'")
r1("ATOM='.fig,.pre,.dam,.note,.tw,.tw-pair,.algo,table,figure,.ckp,.unote,h3,h4,p.ref'", "ATOM='.pre,.damrow,.ebox,.nbox,.figrow,.warnline,.chips,.tl,.tw,.cards,.flow,table,figure,.ckp,.unote,h3,h4,.sub2,li'")
r1("SOFT='.tw,.tw-pair,table,.flow,.algo,.fig,.dam,.note'", "SOFT='.tw,table,.flow,.figrow,.bookfig,.damrow,.ebox,.nbox,.gref'")
r1("fig=c.matches('.fig')", "fig=c.matches('.bookfig,.figrow')")
r1("'main .sumtop a[href^=\"#\"]'", "'main .sumwrap a[href^=\"#\"]'"); r1("a.closest('.sumtop')", "a.closest('.sumwrap')")
r1("x=b.querySelectorAll('.cbh,.cb1');for(i=0;i<x.length;i++)x[i].classList.remove('cbh','cb1')}", "x=b.querySelectorAll('.cbh,.cb1,.cbw');for(i=0;i<x.length;i++)x[i].classList.remove('cbh','cb1','cbw')}")
r1("bs.width=cw+'px';\n", "bs.width=cw+'px';\n      KD(b).forEach(function(k){if(k.matches('.damrow,.ebox,.nbox,.chips,.figrow,.bookfig,.pre')&&k.getBoundingClientRect().height>H*0.72)k.classList.add('cbw')});\n")
# کارت‌های .hcard بین دو ستون شکسته می‌شوند: بچه‌هایشان مثل بچه‌های خود بلوک چیده می‌شوند
r1("function clear(b){", "function KD(b){var o=[];[].forEach.call(b.children,function(c){if(c.classList.contains('hcard'))o.push.apply(o,KD(c));else o.push(c)});return o}\nfunction inB(p,b){return p===b||p.classList.contains('hcard')}\nfunction clear(b){")
r1("  var k=b.children;\n  for(var i=0;i<k.length;i++){var c=k[i];", "  var k=KD(b);\n  for(var i=0;i<k.length;i++){var c=k[i];")
r1("function rowsOK(b,H){var m=[],k=b.children,", "function rowsOK(b,H){var m=[],k=KD(b),")
r1("q.up&&q.up.parentNode===b?", "q.up&&inB(q.up.parentNode,b)?"); r1("q.e.tagName==='H4'&&q.e.parentNode===b", "q.e.tagName==='H4'&&inB(q.e.parentNode,b)")
js['col'] = c
for k_, v in js.items(): assert '</script' not in v, k_
mid = re.sub(r'<script>try\{.*?</script>', '', g[gst.end():b0], flags=re.S)
boot = '<script>try{var R=document.documentElement,t=JSON.parse(localStorage.getItem("' + PX + 'theme"))||(localStorage.getItem("theme")==="day"?"light":"dark");if(t!=="light")t="dark";R.setAttribute("data-theme",t);if(t==="light")R.classList.add("day");if(localStorage.getItem("wide")==="1")R.classList.add("wide")}catch(e){}</script>'
mid = mid.replace('</head>', boot + '\n</head>'); assert boot in mid
o = g[:gst.start()] + css + mid + body + '</main>' + chrome + ''.join('<script%s>%s</script>\n' % (' id="colFixJs"' if k_ == 'col' else '', js[k_]) for k_ in ('book', 'cv', 'eng', 'fs', 'fx', 'kb', 'turn', 'col')) + '</body></html>\n'
open(dst, 'w', encoding='utf8').write(o); print('ok', len(g), '->', len(o), 'chapters', nch, 'figures', imgs)
