#!/usr/bin/env python3
"""کتاب «بانک سؤال عفونی» را با ابزارهای نورولوژی می‌سازد.
  python3 tools/infectious/build.py infectious-old.html neuro.html out.html
ورودی اول نسخهٔ قدیمی کتاب است (v36 در books.json؛ در تاریخچهٔ گیت). متن کتاب و ترتیب هیچ‌چیز عوض نمی‌شود؛ فقط:
کلاس blk روی توضیح‌ها، فهرست بازشوی اول کتاب، و لینک «درسنامهٔ این بخش» زیر هر بخش جمع‌بندی (هر دو ui هستند و در شمارش هایلایت نمی‌آیند)."""
import base64, collections, io, math, os, re, sys
import lxml.html
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from engine import engine, between
src, ref, dst = sys.argv[1:4]
g = open(src, encoding='utf8').read(); n = open(ref, encoding='utf8').read()
nstyle = [m for m in re.finditer(r'<style([^>]*)>(.*?)</style>', n, re.S)]
nscript = [m for m in re.finditer(r'<script([^>]*)>(.*?)</script>', n, re.S)]
gstyle = [m for m in re.finditer(r'<style([^>]*)>(.*?)</style>', g, re.S)]
gscript = [m for m in re.finditer(r'<script([^>]*)>(.*?)</script>', g, re.S)]
def pick(L, key, span=900):
    r = [m.group(2) for m in L if key in m.group(2)[:span]]; assert len(r) == 1, (key, len(r)); return r[0]

# ================= CSS =================
fonts = next(m.group(2) for m in nstyle if m.group(2).lstrip().startswith('@font-face'))
ncss = next(m.group(2) for m in nstyle if '/* ---------- cover ---------- */' in m.group(2))
ncss9 = next(m.group(2) for m in nstyle if 'ابزارهای تازه (از کتاب عفونی)' in m.group(2))
lsfix = next(m.group(2) for m in nstyle if 'lsFix' in m.group(1))
old = [re.sub(r'@font-face\{.*?\}\n?', '', m.group(2), flags=re.S) for m in gstyle]
base = next(x for x in old if '/* ---------------- question ---------------- */' in x)
dark = next(x for x in old if '===== حالت شب' in x); part = next(x for x in old if '===== دکمهٔ تم =====' in x)
summ = next(x for x in old if 'chapter summaries (stage 5)' in x); pdf1 = next(x for x in old if 'pdf explanations (stage 5)' in x); pdf2 = next(x for x in old if 'pdf pamphlet answers' in x)
# صفحه‌بندی چاپ، جلد و صفحهٔ شروع فصلِ نسخهٔ چاپی در این کتاب نیست
base = between(base, ':root{', '/* ---------------- pages') + base[base.index('/* ---------------- front matter'):base.index('/* ---------------- chapter opener')] + \
       base[base.index('/* ---------------- headings'):base.index('/* ---------------- end page')] + base[base.index('.supp-labs{'):]
assert '@page' not in base
root = lambda s: between(s, ':root{', 'html{touch-action')
tests = between(part, '/* ---------- tests ---------- */', '/* ---------- floating buttons')
study = between(part, '/* ---------- study modes ---------- */', 'body.focus-on main .topic :is(')
neon = between(part, 'main .bx:not(td):not(th):not(tr)', '.themebtn{transition')
book = between(part, '/* ---- book hero', '/* ---- highlight panel') + part[part.index('bdi.nwr{'):part.index('/* ---- two highlighters')] + part[part.index('/* ---- branching flowchart'):]
tests = tests.replace('.quiz-on .q:not(.answered) .ans{', '.quiz-on .q:not(.answered):not(.peekq) .ans{'); assert '.peekq' in tests
inf = base + dark[dark.index('@media screen{'):] + 'html{touch-action:manipulation}\nmain .topic{touch-action:pan-y pinch-zoom}\n.topic{scroll-margin-top:10px;content-visibility:auto;contain-intrinsic-size:auto 2400px}\n.chapter,.q{scroll-margin-top:10px}\n.tw{overflow-x:auto;-webkit-overflow-scrolling:touch}\n' + tests + book + summ + pdf1 + pdf2
# واحدهای چاپی (mm و pt) به rem: همان اندازهٔ قبلی، ولی با اندازهٔ متن بزرگ و کوچک می‌شود و zoom لازم ندارد
# رنگ‌هایی که پوستهٔ تازه تعریف می‌کند از تعریف‌های قدیمیِ شب برداشته می‌شود
lux = open(os.path.join(HERE, 'lux.css'), encoding='utf8').read(); own = set(re.findall(r'(--[\w-]+):', between(lux, ':root{', '}')))
inf, k = re.subn(r'(html\[data-theme="dark"\]\{\n  color-scheme:dark;)(.*?)(\n\})', lambda m: m.group(1) + re.sub(r'(--[\w-]+):[^;]*;', lambda v: '' if v.group(1) in own else v.group(0), m.group(2)) + m.group(3), inf, flags=re.S); assert k == 1
f = lambda x: ('%.4f' % x).rstrip('0').rstrip('.')
inf = re.sub(r'(?<![\w.#-])(-?)(\d*\.?\d+)(mm|pt)\b', lambda m: m.group(1) + f(float(m.group(2)) * (.226772 if m.group(3) == 'mm' else .08)) + 'rem', inf)
assert not re.search(r'\d(mm|pt)\b', inf), re.search(r'.{30}\d(mm|pt)\b', inf).group(0)
# زمینه‌ها و خط‌های خنثی از پوستهٔ تازه رنگ می‌گیرند
for a, b in (('#0f171b|#0b1215|#101a1e', 'var(--page)'), ('#162026', 'var(--card)'), ('#131d22|#131e23|#1a252b|#1d272d|#18272d|#f6fafb|#f1f7f8|#fbfdfd|#f8fbfb|#f4f6f8|#f2f4f6', 'var(--soft)'),
             ('#2b3c44|#2c3b42|#2c3f47|#2a3a41|#2f434b|#3b5560|#3b5058|#d3e2e6|#c9dade|#e0eaec|#cfe0e4|#cfdade|#d6e4e8|#e3ecee|#b9cbd0', 'var(--line)')):
    inf = re.sub('(?:' + a + ')(?![0-9a-fA-F])', b, inf)
inf = inf.replace(',#fff;border:1px solid rgba(var(--c)', ',var(--card);border:1px solid rgba(var(--c)').replace('rgba(var(--c),.03)),#fff', 'rgba(var(--c),.03)),var(--card)')
js_e = engine(pick(nscript, "P='neuro-book:v1:', $=function"), pick(gscript, "P='inf-qb:v1:', $=function"))
unit = re.search(r"var UNIT='([^']+)'", js_e).group(1); assert '.pdfsec>ul>li' in unit
inf += study + 'body.focus-on main .topic :is(' + unit + '),body.focus-on .sumhero{opacity:var(--fxo,.1)}\nbody.focus-on main .topic .fx{opacity:1!important}\n'
sec = lambda a, b: between(ncss, a, b)
nt = (sec('.tocl{', '/* ---------- chapter') + sec('/* ---------- floating buttons', '#score{') + sec('/* ---------- drawer', '@media(max-width:859px){\n  html{--fs')
      + sec('.pre{margin', '/* ---------- flashcards') + sec('/* ---------- flashcards', '/* ---------- figures (personal') + sec('#figv{', '/* ---------- tap highlighting')
      + sec('/* ---------- tap highlighting', 'main .blk,main .tests') + ncss[ncss.index('#fsBtn,#wideBtn{top:'):ncss.index('main li.bx{border-radius')] + ncss[ncss.index('#fxDim{position'):] + ncss9)
nt = re.sub(r'html\.wide \.page[^\n]*\n', '', nt)
nt = '\n'.join(l for l in nt.split('\n') if not re.match(r'html\[data-theme="dark"\] [^{]*\{(background|color):#(2b3c66|2f4a8a)', l))
for a in ('--cm', '--cs', '--cd', '--c2', '--c'):
    nt = re.sub(re.escape(a) + r'(?![\w-])', {'--cm': '--ucm', '--cs': '--ucs', '--cd': '--ucd', '--c2': '--uc2', '--c': '--uc'}[a], nt)
LS = os.path.join(HERE, '..', 'landscape')
col = open(os.path.join(LS, 'col.css'), encoding='utf8').read().replace('var(--c2)', 'var(--uc2)').replace('var(--cd)', 'var(--ucd)')
css = '<style>' + fonts + '</style>\n<style id="book">\n' + inf + '</style>\n<style id="tools">\n' + nt + neon + '</style>\n<style id="lux">\n' + lux + '</style>\n<style id="lsFix">' + lsfix + '</style>\n<style id="colFix">\n' + col + '</style>'
assert 'data-theme="fire"' not in css

# ================= متن: فقط کلاس و ui =================
b0 = g.index('<main'); b1 = g.rindex('</main>'); body = g[b0:b1]
imgs = 0
def lazy(m):
    global imgs
    from PIL import Image
    t = m.group(0); d = re.search(r' src="data:image/[a-z]+;base64,([A-Za-z0-9+/=]+)"', t)
    if not d: return t
    w, h = Image.open(io.BytesIO(base64.b64decode(d.group(1)))).size; imgs += 1
    return t.replace(' src="', ' src="data:image/svg+xml,%%3Csvg xmlns=\'http://www.w3.org/2000/svg\' width=\'%d\' height=\'%d\'/%%3E" data-src="' % (w, h), 1).replace(' loading="lazy"', '')
body = re.sub(r'<img\b[^>]*>', lazy, body); assert imgs == 52, imgs
blobs = []
def stash(m): blobs.append(m.group(0)); return 'data:@%d@' % (len(blobs) - 1)
body = re.sub(r'data:image/[a-z+]+;base64,[A-Za-z0-9+/=]+', stash, body)
def cl(e): return (e.get('class') or '').split()
def raw(e): return any((x or '').strip() for x in [e.text] + [k.tail for k in e])   # متن خام بدون بند: نمی‌شود دو ستونه‌اش کرد
D = lxml.html.fromstring(body.encode() + b'</main>', parser=lxml.html.HTMLParser(encoding='utf-8'))
EX = D.xpath('//div[contains(concat(" ",normalize-space(@class)," ")," exp ")]'); PS = D.xpath('//div[contains(concat(" ",normalize-space(@class)," ")," pdfsec ")]')
def mark(name, els, bad):
    global body
    it = iter(els); k = 0
    def r(m):
        nonlocal k
        e = next(it); assert name in cl(e)
        if bad(e): return m.group(0)
        k += 1; return m.group(0)[:-1] + ' blk"'
    body, c = re.subn(r'(?<=<div class=")(?:[^"]* )?%s(?: [^"]*)?"' % name, r, body); assert c == len(els), (name, c, len(els)); return k
ne = mark('exp', EX, lambda e: raw(e) or any('pdfsec' in cl(k) for k in e)); np = mark('pdfsec', PS, raw)
# لینک «درسنامهٔ این بخش» زیر هر بخش جمع‌بندی. شماره‌ها شمارهٔ مبحث‌اند؛ مبحث بزرگ (یا مبحثی که چند بخش به آن می‌رسند) به سؤالی می‌رود که پاسخش بیشترین اشتراک را با آن بخش دارد
MAP = {1: [[1], [1]], 2: [[1], [2], [3], [4, 5, 7], [6], []], 3: [[1], [2], [3], [5], [6], [7], [8, 9, 10], [11]], 4: [[1], [2], [3], [3], [4], [5]],
  5: [[1], [2], [3], [4], [6, 7, 8, 10], [11], [12], [13]], 6: [[1], [2, 10], [5, 6, 7, 9], [3], [11], [12, 13]], 7: [[2], [3], [3], [4], [4], [5], [6], [7]],
  8: [[2], [4], [3], [5], [5], [6]], 9: [[1, 2], [3], [4], [4], [4], [5]], 10: [[1, 4], [5], [6], [9], [7], [8], [10], [11]],
  11: [[1], [2, 3], [4, 5, 6, 9], [7, 8], [10, 13, 14], [11, 12], [1, 15]], 13: [[1, 2, 4, 5], [3], [6], [1], [6, 7]], 14: [[1], [2], [3], [5]], 15: [[2]] * 5, 16: [[1]] * 6,
  17: [[1], [1], [2], [3]], 18: [[5], [5], [3], [1, 2, 4]], 19: [[1], [2, 3], [1], [4]], 20: [[4], [1], [2], [3, 5]], 21: [[3], [1], [2], [4]], 22: [[1], [1], [1], [2]],
  23: [[1]] * 4, 24: [[1]] * 4, 25: [[6], [5], [7], [2], [4], [1]], 26: [[4], [3], [3], [3], [3], [2], [2], [1]], 29: [[4], [3], [1], [1], [2]], 30: [[5], [3], [4], [2], [6]],
  31: [[2], [2], [2], [1]], 32: [[1]] * 5, 33: [[1]] * 2, 34: [[4, 5], [1], [2, 3]], 35: [[2], [2], [2], [2], [1]], 36: [[2], [2], [3, 4, 5], [6, 7], [8], [9]],
  37: [[5], [2], [3], [4], [4]], 38: [[3], [4], [1], [2]], 39: [[2], [5, 6], [7, 8], [4], [1], [3]], 40: [[2], [3], [5], [5], [1, 4]], 41: [[3], [2, 4, 5], [1], [2, 4, 5]],
  42: [[3], [3], [2], [1, 4, 5]], 43: [[4], [1], [4], [4], [2, 3]]}
BEST = {'ch7-sum-4': 'ch7-q15', 'ch26-sum-3': 'ch26-q33', 'ch31-sum-2': 'ch31-q11'}   # جاهایی که انتخاب خودکار بهترین نبود
tok = lambda t: re.findall(r'[A-Za-z]+|[\u0600-\u06ff]{3,}|\d+', t.replace('ي', 'ی').replace('ك', 'ک').replace('\u200c', ' ').lower())
links = {}
for ch in D.xpath('//article'):
    c = int(ch.get('id')[2:]); S = {t.get('id'): t for t in ch.findall('section')}
    ss = [x for x in S['ch%d-jsum' % c] if 'ss' in cl(x)]; assert len(ss) == len(MAP[c]), (c, len(ss))
    use = collections.Counter(t for x in MAP[c] for t in x)
    for s, tl in zip(ss, MAP[c]):
        w = collections.Counter(tok(s.text_content())); out = []
        for t in tl:
            sect = S['ch%d-s%d' % (c, t)]; qs = [q for q in sect if 'q' in cl(q)]; to = sect.get('id')
            if len(qs) > 6 or (use[t] > 1 and len(qs) > 1):
                df = collections.Counter(); docs = [set(tok(q.text_content())) for q in qs]; [df.update(x) for x in docs]
                sc = [sum(min(w[k], 3) * math.log((len(qs) + 1) / (df[k] + .2)) for k in w if k in x) for x in docs]; to = BEST.get(s.get('id')) or qs[sc.index(max(sc))].get('id')
            out.append((to, sect.find('h2').text_content().strip()))
        links[s.get('id')] = out
def sumlinks(m):
    sid = m.group(1); L = links[sid]
    if not L: return m.group(0)
    a = ''.join('<a class="sgo" href="#%s">%s</a>' % (i, 'درسنامهٔ این بخش' if len(L) == 1 else 'درسنامهٔ ' + t) for i, t in L)
    i = m.start(); j = body.index('<div class="static">', i); d = 0
    for q in re.finditer(r'<div\b|</div>', body[j:]):
        d += 1 if q.group(0) != '</div>' else -1
        if d == 0: ins.append((j + q.end(), '<div class="sft ui">' + a + '</div>')); return
    raise SystemExit('static? ' + sid)
ins = []; [sumlinks(m) for m in re.finditer(r'<div class="ss"[^>]*\bid="(ch\d+-sum-\d+)"', body)]
assert len(ins) == 204, len(ins)
out = []; p = 0
for at, t in ins: out += [body[p:at], t]; p = at
body = ''.join(out) + body[p:]
# فهرست بازشوی اول کتاب؛ راهنمای علامت‌ها جمع می‌شود و فهرست قبلی پنهان می‌ماند، چون شمارش هایلایت‌ها از رویشان رد می‌شود
a = '<section class="frontbox"><div class="ftitle">راهنمای جزوه</div>'; b = '<section class="frontbox booktoc">'; assert body.count(a) == 1 and body.count(b) == 1
i = body.index(a); j = body.index('</section>', i) + 10
body = body[:i] + '<section class="toc-sec ui" id="toc"><h2 class="sec-h">فهرست فصل‌ها<small>روی هر فصل بزن تا مباحثش باز شود</small></h2><div class="tocl" id="tocl"></div></section><details class="guide"><summary class="ui">راهنمای علامت‌ها و کادرهای کتاب</summary>' + body[i:j] + '</details>' + body[j:]
body = body.replace(b, '<section class="frontbox booktoc" hidden>')
body = re.sub(r'data:@(\d+)@', lambda m: blobs[int(m.group(1))], body)

# ================= دکمه‌ها و کشو: از نورولوژی =================
i = n.rindex('</main>') + 7; chrome = n[i:n.index('<script>window.BOOK', i)]
def c1(a, b):
    global chrome
    assert chrome.count(a) == 1, (a, chrome.count(a)); chrome = chrome.replace(a, b)
c1('<div class="dr-top"><b>نورولوژی</b>', '<div class="dr-top"><b>بانک سؤال عفونی</b>'); c1('فصل‌ها، مباحث و عنوان‌ها', 'فصل‌ها، مبحث‌ها و بخش‌های جمع‌بندی')
c1('<button type="button" data-mode="pre" aria-pressed="true">سؤال قبل از متن</button>', '')
chrome, k = re.subn(r'<div class="set"><span>سؤال قبل از متن<small>.*?</div>\n', '', chrome); assert k == 1
c1('کلمه‌های بولد پنهان می‌شوند؛ با ضربه باز می‌شوند', 'کلمه‌های بولد توضیح‌ها پنهان می‌شوند؛ با ضربه باز می‌شوند')
c1('<div class="set-h">فلش‌کارت</div>', '<div class="set-h">فلش‌کارت</div>\n<div class="set"><span>دکمهٔ فلش‌کارت آخر هر مبحث<small>کارت صحیح/غلط از کلمه‌های بولد توضیح‌ها</small></span><button class="sw" id="swFcOn" type="button" aria-pressed="false" aria-label="فلش‌کارت"></button></div>')
assert 'نورولوژی' not in chrome
chrome += ''.join(re.findall(r'<button[^>]*id="(?:fsBtn|wideBtn)".*?</button>', n, re.S)) + re.search(r'<div[^>]*id="fxDim".*?</div>', n, re.S).group(0)
assert chrome.count('id="fsBtn"') == chrome.count('id="fxDim"') == 1

# ================= اسکریپت‌ها =================
P = lambda s: s.replace('neuro-book:v1:', 'inf-qb:v1:')
js = {'book': next(m.group(2) for m in gscript if m.group(2).startswith('window.BOOK='))}
nofc = os.path.join(HERE, 'nofc.txt')   # مبحث‌هایی که کمتر از ۳ کارت دارند (test/decks.py می‌سازد)
js['book'] += ';window.NOFC=' + repr(open(nofc).read().split() if os.path.exists(nofc) else []) + ';'
js['cv'] = P(pick(nscript, 'smooth scrolling: off-screen')).replace("k=T[i].querySelectorAll('p,li,tr,h2,h3,h4')", "k=T[i].querySelectorAll('p,li,tr,h2,h3,h4,.qh,.damrow,.node,.chip')").replace("ls('cloze')+'|'+STATIC", "ls('cloze')+'|'+ls('quiz')+'|'+STATIC")
assert "ls('quiz')" in js['cv'] and '.qh,.damrow' in js['cv']
js['eng'] = js_e
js['fs'] = pick(nscript, "fb=document.getElementById('fsBtn')").replace("'oll-wide'", "'wide'")
js['fx'] = P(pick(nscript, "box=$('fxDim')")).replace("K='oll-fx-dim'", "K='fx-dim'"); assert "K='fx-dim'" in js['fx'] and "'wide'" in js['fs']
js['pdf'] = pick(gscript, "closest('.pdfsec>.pdfh')")
js['kb'] = pick(nscript, '(function(){function k(){var a=document.activeElement'); js['turn'] = pick(nscript, 'keep reading place when the screen turns')
c = open(os.path.join(LS, 'col.js'), encoding='utf8').read()
def r1(a, b):
    global c
    assert c.count(a) == 1, (a, c.count(a)); c = c.replace(a, b)
BX = '.damrow,.tip,.warn,.imp,.starbox,.opinion,.newblk,.remind,.xref,.note,.ntr,.mnm,.xbox,.hyb,.bookfig'
r1("NOA='h2,h3,h4'", "NOA='h2,h3,h4,.xh,.sumh,.tcap'")
r1("ATOM='.fig,.pre,.dam,.note,.tw,.tw-pair,.algo,table,figure,.ckp,.unote,h3,h4,p.ref'", "ATOM='.pre," + BX + ",.fu,.sum,.tw,.tscroll,.flow,.split,.ladder,table,figure,.ckp,.unote,h3,h4,.xh,.sumh,.tcap,li'")
r1("SOFT='.tw,.tw-pair,table,.flow,.algo,.fig,.dam,.note'", "SOFT='.tw,.tscroll,table,.flow," + BX + "'")
r1("fig=c.matches('.fig')", "fig=c.matches('.bookfig')")
r1("'main .sumtop a[href^=\"#\"]'", "'main .sumwrap a[href^=\"#\"]'"); r1("a.closest('.sumtop')", "a.closest('.sumwrap')")
r1("x=b.querySelectorAll('.cbh,.cb1');for(i=0;i<x.length;i++)x[i].classList.remove('cbh','cb1')}", "b.classList.remove('cb0');x=b.querySelectorAll('.cbh,.cb1,.cbw');for(i=0;i<x.length;i++)x[i].classList.remove('cbh','cb1','cbw')}")
r1("bs.width=cw+'px';\n", "bs.width=cw+'px';\n      [].forEach.call(b.children,function(k){if(k.matches('" + BX + "')&&k.getBoundingClientRect().height>H*0.72)k.classList.add('cbw')});\n")
# توضیح کوتاه (تا حدود پنج خط) دو ستونه نمی‌شود؛ توضیحِ سؤالِ جواب‌نداده پنهان است و وقتی باز شد چیده می‌شود
r1("  clear(b);b.__cb=0;\n", "  clear(b);b.__cb=0;\n  b.classList.add('cb0');if(b.getBoundingClientRect().height<=Math.min(190,H*0.5)){r=b.getBoundingClientRect();b.__w=r.width;b.__h=r.height;return}b.classList.remove('cb0');\n")
r1("var b=en.target;if(b.__h==null)return;var r=b.getBoundingClientRect();", "var b=en.target,r=b.getBoundingClientRect();if(b.__h==null){if(r.height)hit=true;return}")
js['col'] = c
for k_, v in js.items(): assert '</script' not in v, k_
boot = '<script>try{var R=document.documentElement,t=JSON.parse(localStorage.getItem("inf-qb:v1:theme"))||(localStorage.getItem("ib-theme")==="dark"?"dark":"light");if(t!=="light")t="dark";R.setAttribute("data-theme",t);if(t==="light")R.classList.add("day");if(localStorage.getItem("wide")==="1")R.classList.add("wide")}catch(e){document.documentElement.classList.add("day")}</script>'
head = '<!DOCTYPE html>\n<html dir="rtl" lang="fa">\n<head>\n<meta charset="utf-8"/>\n<meta content="width=device-width,initial-scale=1,viewport-fit=cover" name="viewport"/>\n<meta name="color-scheme" content="light dark"/>\n<title>بانک سؤال عفونی</title>\n' + css + boot + '\n</head>\n'
mid = g[g.index('<body'):b0]; assert mid.strip().startswith('<body') and len(mid) < 40, mid
mid = mid.replace('<body', '<body class="quiz-on"', 1)
o = head + mid + body + '</main>' + chrome + ''.join('<script%s>%s</script>\n' % (' id="colFixJs"' if k_ == 'col' else '', js[k_]) for k_ in js) + '</body></html>\n'
open(dst, 'w', encoding='utf8').write(o); print('ok', len(g), '->', len(o), 'blk', ne, np, 'links', len(ins), 'figures', imgs)
