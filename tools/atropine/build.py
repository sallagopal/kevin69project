#!/usr/bin/env python3
"""کتاب «ارولوژی آتروپین (بازنویسی)» را با همهٔ ابزارهای نورولوژی می‌سازد.
  python3 tools/atropine/build.py OLD.html NEURO.html OUT.html
OLD نسخهٔ ۱۹ کتاب است (قبل از این کار؛ در تاریخچهٔ گیت). متن کتاب و ترتیبش عوض نمی‌شود: فقط ظرف .blk / .tests / .qgrid،
لینک «درسنامه» زیر بخش‌های جمع‌بندی و فهرست بازشوی اول کتاب (همه ui) اضافه می‌شود. links.json: جمع‌بندی ← مبحث، و سؤالِ قبل از هر تیتر."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from engine import engine, BLK, CLZX, UNIT
src, ref, dst = sys.argv[1:4]
g = open(src, encoding='utf8').read(); n = open(ref, encoding='utf8').read()
LK = json.load(open(os.path.join(HERE, 'links.json'), encoding='utf8'))
FA = lambda x: str(x).translate(str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹'))
plain = lambda s: re.sub(r'\s+', ' ', re.sub('<[^>]+>', '', s)).strip()
nst = [m for m in re.finditer(r'<style([^>]*)>(.*?)</style>', n, re.S)]
nsc = [m for m in re.finditer(r'<script([^>]*)>(.*?)</script>', n, re.S)]
gsc = [m for m in re.finditer(r'<script([^>]*)>(.*?)</script>', g, re.S)]
def pick(L, key):
    r = [m.group(2) for m in L if key in m.group(2)]; assert len(r) == 1, (key, len(r)); return r[0]
def cut(s, a, b): i = s.index(a); return s[i:s.index(b, i)]

# ================= CSS =================
fonts = next(m.group(2) for m in nst if m.group(2).lstrip().startswith('@font-face'))
N = pick(nst, '/* ---------- cover ---------- */')
base = N[:N.index('/* ---------- cover')]
toc = cut(N, '/* ---------- toc ----------', '/* ---------- chapter')
chap = cut(N, '.topic{scroll-margin-top', '.ref{display') + cut(N, '.blk{display:flow-root}', '/* ---------- tables')
qs = cut(N, '.qgrid{', '.q-stem{') + cut(N, '.opts{list-style', '.q-show{') + cut(N, '.q-res{', '.quiz-on .q:not(.answered) :is(.exp,.key)') + cut(N, '.quiz-off .q-res', '.exp .ref{')
fab = cut(N, '/* ---------- floating buttons', '#score{')
drw = cut(N, '/* ---------- drawer', '@media(max-width:859px){\n  html{--fs')
stu = cut(N, '.pre{margin', '/* ---------- figures (personal')
tap = cut(N, '/* ---------- tap highlighting', '.dam.bx,.note.bx') + cut(N, 'tr.bx>td{', 'main .blk,main .tests,main .dam') + N[N.index('#fsBtn,#wideBtn{top:'):]
lux = pick(nst, 'پوستهٔ تازه: هم‌رنگ صفحهٔ اول کتابخونه')
lux = '\n'.join(l for l in lux.split('\n') if not re.search(r'\.cover|\.cv-|#prog|\.sumtop|\.csum|\.ref\{|\.chapter-head', l) or l.startswith('html[data-theme="dark"] .tcn'))
css2 = pick(nst, 'ابزارهای تازه (از کتاب عفونی)')
lsfix = next(m.group(2) for m in nst if 'lsFix' in m.group(1))
LS = os.path.join(HERE, '..', 'landscape')
col = open(os.path.join(LS, 'col.css'), encoding='utf8').read()
def ren(s):   # رنگ‌های ابزار نام جدا می‌گیرند، چون هر بخش جمع‌بندی رنگ خودش را در --c دارد
    s = re.sub(r'--c([msd2]?)(?![\w-])', r'--uc\1', s)
    return re.sub(r'\.page\b', '.wrap', s)
mine = open(os.path.join(HERE, 'book.css'), encoding='utf8').read().replace('%CLZX%', CLZX).replace('%UNIT%', UNIT.replace('.topic>h2,', ''))
css = ('<style>' + fonts + '</style>\n<style id="tools">\n' + ren(base + toc + chap + qs + fab + drw + stu + tap + css2) + '</style>\n<style id="lux">\n' + ren(lux) + '</style>\n<style id="book">\n' + mine
       + '</style>\n<style id="lsFix">' + lsfix + '</style>\n<style id="colFix">\n' + ren(col) + '</style>')
assert 'data-theme="fire"' not in css and '%UNIT%' not in css

# ================= متن: فقط ظرف‌ها =================
b0 = g.index('<main'); b1 = g.rindex('</main>'); body = g[b0:b1]; words = plain(body)
BK = json.JSONDecoder().raw_decode(g, g.index('window.BOOK=') + 12)[0]
def element(s, i):
    t, d = re.match(r'<(\w+)', s[i:])[1], 0
    for m in re.finditer(rf'<(/?){t}\b[^>]*>', s[i:]):
        d += -1 if m[1] else 1
        if not d: return i + m.end()
    raise ValueError
subs = {}; npre = nq = nss = 0
def topic(m):
    global npre, nq
    s = m.group(0); tid = m.group(1); pre = iter(LK['pre'][tid]); k = 0; subs[tid] = []
    def tag(q): return f' data-pre="{q}"' if q else ''
    p = next(pre); npre += bool(p)
    s, c = re.subn(rf'<h2 class="sec" id="{tid}-h">', f'<h2 class="sec" id="{tid}-h"{tag(p)}>', s); assert c == 1, tid
    s, c = re.subn(r'<div class="hcard dars">', '<div class="hcard dars blk">', s); assert c == 1, tid
    a = s.index('<div class="hcard dars blk">'); e = element(s, a); d = s[a:e]
    def h4(x):
        nonlocal k; global npre
        k += 1; q = next(pre); npre += bool(q); subs[tid].append({'id': f'{tid}-p{k}', 't': plain(x.group(1))})
        return f'<h4 id="{tid}-p{k}"{tag(q)}>{x.group(1)}</h4>'
    d = re.sub(r'<h4>(.*?)</h4>', h4, d, flags=re.S); assert next(pre, 'end') == 'end', tid
    rest = s[e:]; q = [x.start() for x in re.finditer(r'<div class="q"', rest)]; nq += len(q)
    if q:
        assert not rest[:q[0]].strip(), tid
        z = q[0]
        for x in q: assert not rest[z:x].strip(), (tid, rest[z:x][:80]); z = element(rest, x)
        rest = '<div class="tests"><div class="tests-h ui">تست‌های این مبحث</div><div class="qgrid">' + rest[q[0]:z] + '</div></div>' + rest[z:]
    return s[:a] + d + rest
body, c = re.subn(r'<section class="topic" id="(ch\d+-s\d+)">.*?</section>', topic, body, flags=re.S); assert (c, nq) == (108, 582), (c, nq)
def summ(m):
    global nss
    s = m.group(0); ch = m.group(1); P = [x.start() for x in re.finditer(r'<div class="ss"', s)]; M = LK['map'][ch]; assert len(P) == len(M), ch; out = []; p = 0
    for i, t in zip(P, M):
        e = element(s, i); j = s.rindex('</div>', i, e); nss += 1
        for y in t: assert f'id="ch{ch}-s{y}"' in body, (ch, y)
        a = ''.join(f'<a class="sgo" href="#ch{ch}-s{y}">{"درسنامهٔ این بخش" if len(t) == 1 else "درسنامهٔ مبحث " + FA(y)}</a>' for y in t)
        out.append(s[p:j] + '<div class="sft ui">' + a + '</div>'); p = j
    return ''.join(out) + s[p:]
body = re.sub(r'<section class="sumwrap topic" id="ch(\d+)-sum">.*?</section>', summ, body, flags=re.S); assert nss == 73, nss
a = '<section class="frontbox booktoc">'; assert body.count(a) == 1   # فهرست قبلی پنهان می‌ماند چون شمارش هایلایت‌ها از رویش رد می‌شود
body = body.replace(a, '<section class="toc-sec ui" id="toc"><h2 class="sec-h">فهرست فصل‌ها<small>روی هر فصل بزن تا مبحث‌هایش باز شود</small></h2><div class="tocl" id="tocl"></div></section><section class="frontbox booktoc" hidden>')
for ch in BK:
    for t in ch['topics']: t['s'] = subs.get(t['id'], [])
strip_ui = re.sub(r'<div class="sft ui">.*?</div>|<div class="tests-h ui">.*?</div>|<section class="toc-sec ui".*?</section>', '', body, flags=re.S)
assert plain(strip_ui) == words, 'متن کتاب عوض شده'

# ================= دکمه‌ها و کشو: از نورولوژی =================
i = n.rindex('</main>') + 7; chrome = n[i:n.index('<script>window.BOOK', i)]
def r(a, b):
    global chrome
    assert chrome.count(a) == 1, (a, chrome.count(a)); chrome = chrome.replace(a, b)
r('<div class="dr-top"><b>نورولوژی</b>', '<div class="dr-top"><b>ارولوژی آتروپین (بازنویسی)</b>')
r('مباحث و عنوان‌ها', 'مبحث‌ها و عنوان‌ها')
mig = re.search(r'<div class="set" id="migRow" hidden>.*?</button></div>\n', g, re.S).group(0)
at = chrome.index('<button class="btn dng" id="btnReset"'); at = chrome.rindex('<div class="set">', 0, at); chrome = chrome[:at] + mig + chrome[at:]
for k, L in (('fsBtn', 'button'), ('wideBtn', 'button'), ('fxDim', 'div')):
    if f'id="{k}"' not in chrome: chrome += re.search(rf'<{L}[^>]*id="{k}".*?</{L}>', n, re.S).group(0)
for k in ('themeBtn', 'navBtn', 'noteBtn', 'noteEd', 'drawer', 'hlbar', 'hlDot', 'hlDotR', 'toast', 'modal', 'fc', 'fsBtn', 'wideBtn', 'fxDim', 'btnMig', 'btnFcw'): assert chrome.count(f'id="{k}"') == 1, (k, chrome.count(f'id="{k}"'))
assert 'نورولوژی' not in chrome
PF = lambda s: s.replace('neuro-book:v1:', 'uro-atr2:v1:')
js = {'book': 'window.BOOK=' + json.dumps(BK, ensure_ascii=False).replace('</', '<\\/')}
js['cv'] = PF(pick(nsc, 'smooth scrolling: off-screen')).replace("k=T[i].querySelectorAll('p,li,tr,h2,h3,h4')", "k=T[i].querySelectorAll('p,li,tr,h2,h3,h4,.node,.damrow')")
js['eng'] = engine(pick(nsc, "P='neuro-book:v1:', $=function(s,r)"), pick(gsc, "P='uro-atr2:v1:', $=function(s,r)"))
js['fs'] = pick(nsc, "fb=document.getElementById('fsBtn')").replace("'oll-wide'", "'wide'")
js['fx'] = PF(pick(nsc, "box=$('fxDim')")).replace("K='oll-fx-dim'", "K='fx-dim'")
js['kb'] = next(m.group(2) for m in nsc if m.group(2).startswith('(function(){function k(){var a=document.activeElement'))
js['turn'] = pick(nsc, 'keep reading place when the screen turns')
def r2(a, b):
    assert js['turn'].count(a) == 1, a; js['turn'] = js['turn'].replace(a, b)
# وقتی «سؤال قبل از متن» یا یک نوت زیر چشم است هم جا نگه داشته می‌شود (در نورولوژی این‌جا لنگر قدیمی می‌ماند و کتاب می‌پرد)
r2("function pt(){var x=innerWidth/2,y=Math.round(innerHeight*0.3),r=null;", "function pt(){for(var i=0,Y=[.3,.4,.2,.5,.1,.65],a;i<Y.length;i++)if((a=pt1(Math.round(innerHeight*Y[i]))))return a;return null}\nfunction pt1(y){var x=innerWidth/2,r=null;")
r2("if(!e||!e.closest||e.closest('.ui,#drawer,#scrim'))return null;", "if(!e||!e.closest||!e.closest('main')||(e.closest('.ui')&&!e.closest('.pre,.unote')))return null;")
r2("var a=pt();if(!a)return;", "var a=pt();if(!a){A=null;return}")
c = open(os.path.join(LS, 'col.js'), encoding='utf8').read()
def r1(a, b, k=1):
    global c
    assert c.count(a) == k, (a, c.count(a)); c = c.replace(a, b)
r1("NOA='h2,h3,h4'", "NOA='h2,h3,h4,.tcap'")
r1("ATOM='.fig,.pre,.dam,.note,.tw,.tw-pair,.algo,table,figure,.ckp,.unote,h3,h4,p.ref'", "ATOM='.pre,.damrow,.warn,.imp,.tw,.flow,table,.ckp,.unote,h3,h4,.tcap,li'")
r1("SOFT='.tw,.tw-pair,table,.flow,.algo,.fig,.dam,.note'", "SOFT='.tw,table,.flow,.damrow,.warn,.imp'")
r1("'main .sumtop a[href^=\"#\"]'", "'main .sumwrap a[href^=\"#\"]'"); r1("a.closest('.sumtop')", "a.closest('.sumwrap')")
r1("x=b.querySelectorAll('.cbh,.cb1');for(i=0;i<x.length;i++)x[i].classList.remove('cbh','cb1')}", "x=b.querySelectorAll('.cbh,.cb1,.cbw');for(i=0;i<x.length;i++)x[i].classList.remove('cbh','cb1','cbw')}")
# جدول/فلوچارتی که در نصف عرض از صفحه بلندتر می‌شود، با تیترش تمام‌عرض می‌نشیند
r1("bs.width=cw+'px';\n", "bs.width=cw+'px';\n      [].forEach.call(b.children,function(k){if(!k.matches('.tw,.flow,.damrow,.warn,.imp,.pre')||k.getBoundingClientRect().height<=H*0.72)return;k.classList.add('cbw');var p=k.previousElementSibling;while(p&&p.matches('.pre,.unote'))p=p.previousElementSibling;if(p&&p.matches('.tcap'))p.classList.add('cbw')});\n")
js['col'] = c
for k, v in js.items(): assert '</script' not in v, k
migd = next(m.group(0) for m in gsc if 'id="migd"' in m.group(1))
boot = '<script>try{var R=document.documentElement,t=JSON.parse(localStorage.getItem("uro-atr2:v1:theme"))||localStorage.getItem("uro-atr2:theme");t=t==="dark"?"dark":"light";R.setAttribute("data-theme",t);if(t==="light")R.classList.add("day");if(localStorage.getItem("wide")==="1")R.classList.add("wide")}catch(e){document.documentElement.setAttribute("data-theme","light")}</script>'
head = '<!DOCTYPE html>\n<html dir="rtl" lang="fa">\n<head>\n<meta charset="utf-8"/>\n<meta content="width=device-width, initial-scale=1" name="viewport"/>\n<title>ارولوژی آتروپین (بازنویسی)</title>\n' + boot + '\n' + css + '</head>\n<body>\n'
o = head + body + '</main>' + chrome + migd + ''.join('<script%s>%s</script>\n' % (' id="colFixJs"' if k == 'col' else '', v) for k, v in js.items()) + '</body></html>\n'
open(dst, 'w', encoding='utf8').write(o); print('ok', len(g), '->', len(o), '؛ سؤال قبل از متن:', npre, '؛ زیرعنوان:', sum(map(len, subs.values())))
