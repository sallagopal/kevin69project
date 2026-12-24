#!/usr/bin/env python3
"""فصل تازه برای کتاب «جراحی لارنس»: متن ساده (src) را به همان HTML فصل‌های دیگر تبدیل می‌کند و آخر کتاب می‌گذارد.
  python3 tools/lawrence/chap.py check SRC
  python3 tools/lawrence/chap.py add BOOK.html OUT.html SRC [SRC ...]     (عکس‌ها از پوشهٔ fig کنار SRC یا همان پوشه)
فصل تازه همیشه آخر کتاب می‌رود و هیچ متن قبلی عوض نمی‌شود؛ جای هایلایت‌ها و کادرهای ذخیره‌شده از روی ترتیب متن کل کتاب است.
راهنمای قالب src: ابتدای همین فایل، تابع‌های Topic و Sum؛ نمونهٔ کامل: refs/lawrence.bin (c14.txt)."""
import base64, json, os, random, re, sys
FA = str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹')
fa = lambda x: str(x).translate(FA)
COL = ['#b48cff', '#6aa8ff', '#5fd39a', '#ffc857', '#ff8ad0', '#ff7a59', '#7fd6ff', '#9aa6ff', '#ffb15c', '#5fd39a', '#ff5c6c', '#b48cff', '#6aa8ff', '#ffc857']
LV = {1: 'متوسط رو به بالا', 2: 'سخت', 3: 'فوق سنگین'}
die = lambda *a: sys.exit('خطا: ' + ' '.join(map(str, a)))

TOK = re.compile(r"(<[^>]*>)|\(([A-Za-z][^()\u0600-\u06ff<>]*)\)|([A-Za-z][A-Za-z0-9+\-/'’.]*(?: [A-Za-z][A-Za-z0-9+\-/'’]*)*)|(\d+(?:-\d+)+|\d+:\d+|\d+⁵)|(\d+(?:\.\d+)?%?)")
def inl(s):
    s = s.strip().replace('//', '<br/>')
    s = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)
    if '**' in s: die('بولد باز', s)
    def f(m):
        t, en, la, rng, num = m.groups()
        if t: return t
        if en: return '<span class="enw">(<bdi class="en" dir="ltr">%s</bdi>)</span>' % en
        if la:
            e = ''
            while la[-1] in '.-/': e = la[-1] + e; la = la[:-1]
            return '<bdi dir="ltr">%s</bdi>%s' % (la, e)
        if rng: return '<bdi dir="ltr">%s</bdi>' % fa(rng)
        return fa(num).replace('.', '٫').replace('%', '٪')
    return TOK.sub(f, s)
plain = lambda h: re.sub(r'\s+', ' ', re.sub('<[^>]+>', '', h)).strip()
def split2(s):
    if '::' not in s: die('«::» ندارد', s)
    a, b = s.split('::', 1); return a.strip(), b.strip()

def table(rows, tb=False):
    H = [inl(x) for x in rows[0]]; o = ['<tr data-cr="h">' + ''.join('<th>%s</th>' % h for h in H) + '</tr>']
    for r in rows[1:]:
        if len(r) != len(H): die('تعداد خانه', r)
        c = []
        for i, x in enumerate(r):
            v = inl(x); cl = ' data-cl="%s"' % plain(H[i]) if plain(H[i]) else ''
            c.append('<td%s%s>%s</td>' % (cl, (' data-cr="t k"' if len(plain(v)) <= 6 else ' data-cr="t"') if i == 0 else '', v))
        o.append('<tr>' + ''.join(c) + '</tr>')
    b = '\n'.join(o)
    return '<table class="tb">\n%s\n</table>' % b if tb else '<div class="tw"><table>\n%s\n</table></div>' % b
cells = lambda l: [x.strip() for x in l.split('|')]   # بدون | اول و آخر

class Body:
    """خط‌ها: > بند | - فهرست | 1. فهرست شماره‌دار | {عنوان … } الگوریتم | + سر :: متن (کارت) | |a|b| جدول | ~نوع: چیپ | * منظور ناگفته | ? نگاه طراح | ! دام | !! هشدار | & کیس | • خط زمان | @fig نام|عنوان|زیرنویس"""
    def __init__(s, fig, tb=False): s.o = []; s.fig = fig; s.tb = tb
    def run(s, L):
        i = 0; n = len(L)
        def grab(pref):
            nonlocal i; r = []
            while i < n and L[i].startswith(pref): r.append(L[i][len(pref):].strip()); i += 1
            return r
        while i < n:
            l = L[i]
            if not l.strip(): i += 1; continue
            if l.startswith('!!'): i += 1; s.o.append('<div class="warnline">%s</div>' % inl(l[2:]))
            elif l.startswith('! '): i += 1; s.o.append('<div class="damrow"><span class="dam">دام</span>%s</div>' % inl(l[2:]))
            elif l.startswith('? '): i += 1; s.o.append('<div class="box tip">%s</div>' % inl(l[2:]))
            elif l.startswith('& '): i += 1; s.o.append('<div class="case"><b>بیمار:</b> %s</div>' % inl(l[2:]))
            elif l.startswith('> '): i += 1; s.o.append('<p>%s</p>' % inl(l[2:]))
            elif l.startswith('* '): s.o.append('<div class="box imp">\n<ul>\n' + ''.join('<li>%s</li>\n' % inl(x) for x in grab('* ')) + '</ul>\n</div>')
            elif l.startswith('- '): s.o.append('<ul>\n' + ''.join('<li>%s</li>\n' % inl(x) for x in grab('- ')) + '</ul>')
            elif re.match(r'\d+\. ', l):
                r = []
                while i < n and re.match(r'\d+\. ', L[i]): r.append(re.sub(r'^\d+\. ', '', L[i])); i += 1
                s.o.append('<ol>\n' + ''.join('<li>%s</li>\n' % inl(x) for x in r) + '</ol>')
            elif l.startswith('+ '): s.o.append('<div class="cards">\n' + ''.join('<div><span class="h">%s</span>%s</div>\n' % tuple(map(inl, split2(x))) for x in grab('+ ')) + '</div>')
            elif l.startswith('• '): s.o.append('<div class="tl">\n' + ''.join('<div class="ti">%s</div>\n' % inl(x) for x in grab('• ')) + '</div>')
            elif l.startswith('|'): s.o.append(table([cells(x) for x in grab('|')], s.tb))
            elif l.startswith('~'):
                r = []
                for x in grab('~'):
                    k, t = x.split(':', 1); k = k.strip(); assert k in ('nm', 'ok', 'no', 'dq', ''), x
                    r.append('<span class="chip%s">%s</span>' % (' ' + k if k else '', inl(t)))
                s.o.append('<div class="chips">' + ''.join(r) + '</div>')
            elif l.startswith('### '): i += 1; s.o.append(('<div class="sub2">%s</div>' if s.tb else '<h4>%s</h4>') % inl(l[4:]))
            elif l.startswith('@fig '): i += 1; s.o.append(s.figure(l[5:]))
            elif l.startswith('{flow'):
                j = L.index('}', i); s.o.append(s.flow(L[i + 1:j])); i = j + 1
            elif l.startswith('{'):
                j = L.index('}', i); s.o.append(s.algo(l[1:].strip(), L[i + 1:j])); i = j + 1
            else: die('خط ناشناخته', l)
        return '\n'.join(s.o)
    def figure(s, a):
        f, alt, cap = [x.strip() for x in a.split('|')]
        from PIL import Image
        p = next(os.path.join(s.fig, f + e) for e in ('.webp', '.png', '.jpg') if os.path.exists(os.path.join(s.fig, f + e)))
        w, h = Image.open(p).size
        d = 'data:image/%s;base64,%s' % (p.rsplit('.', 1)[1].replace('jpg', 'jpeg'), base64.b64encode(open(p, 'rb').read()).decode())
        ph = "data:image/svg+xml,%%3Csvg xmlns='http://www.w3.org/2000/svg' width='%d' height='%d'/%%3E" % (w, h)
        return '<figure class="bookfig"><img width="%d" height="%d" decoding="async" alt="%s" src="%s" data-src="%s"/><figcaption>%s</figcaption></figure>' % (w, h, alt, ph, d, inl(cap))
    def algo(s, t, L):   # قدم :: متن | .قدم :: آخر | !قدم :: هشدار | v فلش | / سر :: متن (دوشاخه) | بقیه مثل بدنه
        o = ['<div class="algo">', '<div class="ttl">%s</div>' % inl(t)]; i = 0
        while i < len(L):
            l = L[i].strip()
            if not l: i += 1; continue
            if l == 'v': o.append('<div class="arrow">⬇</div>'); i += 1
            elif l.startswith('/ '):
                r = []
                while i < len(L) and L[i].strip().startswith('/ '): r.append(split2(L[i].strip()[2:])); i += 1
                o.append('<div class="split">\n' + ''.join('<div><span class="h">%s</span>%s</div>\n' % (inl(a), inl(b)) for a, b in r) + '</div>')
            elif l[0] in '|~+-•' or l.startswith('!!'):
                j = i; p = l[0]
                while j < len(L) and L[j].strip().startswith(p): j += 1
                o.append(Body(s.fig).run([x.strip() for x in L[i:j]])); i = j
            else:
                c = {'.': ' end', '!': ' warn'}.get(l[0], ''); a, b = split2(l[1:] if c else l)
                o.append('<div class="st%s"><span class="k">%s</span>%s</div>' % (c, inl(a), inl(b))); i += 1
        return '\n'.join(o) + '\n</div>'
    def flow(s, L):   # dq|ok|no|nb|-- متن ؛ v متن فلش ؛ < برچسب y|n|- | نوع | متن (شاخه‌ها پشت هم)
        o = ['<div class="flow">']; i = 0
        nd = lambda k, t: '<div class="node%s">%s</div>' % ('' if k == '--' else ' ' + k, inl(t))
        while i < len(L):
            l = L[i].strip()
            if not l: i += 1; continue
            if l.startswith('< '):
                r = []
                while i < len(L) and L[i].strip().startswith('< '): r.append([x.strip() for x in L[i].strip()[2:].split('|')]); i += 1
                o.append('<div class="br%s">\n' % (' b3' if len(r) == 3 else '') + ''.join('<div><span class="lab%s">%s</span>%s</div>\n' % ({'y': ' y', 'n': ' n', '-': ''}[a], inl(b), nd(c, d)) for a, b, c, d in r) + '</div>')
                if len(r) > 3: die('بیشتر از سه شاخه', r)
            elif l == 'v' or l.startswith('v '): o.append('<div class="dn">⬇%s</div>' % (' ' + inl(l[2:]) if len(l) > 1 else '')); i += 1
            else:
                k, t = l.split(' ', 1); assert k in ('dq', 'ok', 'no', 'nb', '--'), l
                o.append(nd(k, t)); i += 1
        return '\n'.join(o) + '\n</div>'

class Chapter:
    def __init__(s, path):
        s.fig = os.path.dirname(os.path.abspath(path)); s.fig = next((d for d in (os.path.join(s.fig, 'fig'),) if os.path.isdir(d)), s.fig); s.m = {}; s.T = []; s.qn = 0; s.Q = []
        cur = None
        for l in open(path, encoding='utf8').read().split('\n'):
            l = l.rstrip()
            if l.startswith('//'): continue
            m = re.match(r'@(id|n|title|h1|sub|foot|sumlead) (.*)', l)
            if m: s.m[m.group(1)] = m.group(2); continue
            m = re.match(r'#(S?)(\d+) (.*)', l)
            if m: cur = {'S': bool(m.group(1)), 'n': int(m.group(2)), 't': m.group(3), 'L': []}; s.T.append(cur); continue
            if cur: cur['L'].append(l)
        s.id = s.m['id']; s.n = s.id[1:]
        s.rng = random.Random(s.id); s.last = []; s.cnt = [0] * 4; s.key = [0] * 4; s.show = 0; s.vol = []
    def slot(s):
        c = [i for i in range(4) if not (len(s.last) > 1 and s.last[-1] == s.last[-2] == i)]
        mn = min(s.cnt[i] for i in c); i = s.rng.choice([i for i in c if s.cnt[i] <= mn + 1]); s.last.append(i); s.cnt[i] += 1; return i
    # Q2 یا Q2= (ترتیب ثابت) + برچسب زنجیره. Q2x = کنار گذاشته: در کتاب نمی‌آید ولی id و ترتیب گزینهٔ بقیه عوض نمی‌شود (جواب‌های ذخیره‌شده سر جایشان می‌مانند)
    def question(s, head, L):
        m = re.match(r'Q([123])(=?)x?\s*(.*)', head); lv = int(m.group(1)); tw = m.group(3).strip(); drop = bool(re.match(r'Q[123]=?x', head))
        s.qn += 1; qid = '%s-q%d' % (s.id, s.qn); opts = []; op = []; stem = []
        for l in L:
            if l[:2] in ('+ ', '- '): a, b = split2(l[2:]); opts.append([a, l[0] == '+', b])
            elif l.startswith('op '): op.append(l[3:])
            else: stem.append(l)
        if len(opts) != 4 or sum(o[1] for o in opts) != 1 or not stem: die('تست خراب', qid, stem)
        if not m.group(2):
            good = next(o for o in opts if o[1]); bad = [o for o in opts if not o[1]]; s.rng.shuffle(bad); k = s.slot(); bad.insert(k, good); opts = bad
        else: k = next(i for i, o in enumerate(opts) if o[1]); s.last.append(k); s.cnt[k] += 1
        if drop: return ''
        s.show += 1; s.key[k] += 1; s.Q.append((qid, lv, k + 1, ' '.join(stem)))
        h = '<div class="q" data-a="%d" data-l="%d"%s id="%s"><div class="qh"><span class="qn">تست %s</span><span class="lvl l%d">%s</span>%s<button aria-label="نشان‌دار کردن این تست" aria-pressed="false" class="star ui" title="نشان‌دار کردن" type="button"></button></div>\n' % (k + 1, lv, ' data-twin="%s"' % inl(tw) if tw else '', qid, fa(s.show), lv, LV[lv], '<span class="twin">%s</span>' % inl(tw) if tw else '')
        h += '<p class="stem">%s</p>\n<ol class="opts">\n' % inl(' '.join(stem)) + ''.join('<li>%s</li>\n' % inl(o[0]) for o in opts) + '</ol>\n'
        h += '<button class="show">جواب و توضیح</button><div class="ans"><p class="key">جواب: گزینهٔ %s</p><ul>\n' % fa(k + 1)
        h += ''.join('<li><b>%s%s:</b> %s</li>\n' % (fa(i + 1), ' (جواب)' if o[1] else '', inl(o[2])) for i, o in enumerate(opts)) + '</ul>\n'
        return h + ''.join('<p class="op">%s</p>\n' % inl(x) for x in op) + '</div>\n</div>'
    def topic(s, T):
        sid = '%s-s%d' % (s.id, T['n']); L = T['L']; qs = []; body = []; i = 0; q0 = s.qn
        while i < len(L):
            if re.match(r'Q[123]=?x?(\s|$)', L[i]):
                j = i + 1
                while j < len(L) and L[j].strip(): j += 1
                qs.append((L[i], L[i + 1:j])); i = j
            else: body.append(L[i]); i += 1
        parts = [[None, []]]
        for l in body:
            if l.startswith('## '): parts.append([l[3:], []])
            else: parts[-1][1].append(l)
        o = []; subs = []
        for h, P in parts:
            if h is None: r = Body(s.fig).run(P); o += [r] if r else []; continue
            t, *pre = [x.strip() for x in h.split('|')]; hid = '%s-h%d' % (sid, len(subs) + 1); subs.append({'id': hid, 't': inl(t)})
            pre = [x for x in (pre[0].split() if pre else []) if not re.match(r'Q[123]=?x', qs[int(x) - 1][0])]
            pa = ' data-pre="%s"' % ' '.join('%s-q%d' % (s.id, q0 + int(x)) for x in pre) if pre else ''
            o.append('<h3%s id="%s">%s</h3>\n%s<div class="ckp ui" data-s="%s"></div>' % (pa, hid, inl(t), Body(s.fig).run(P), hid))
        Q = [q for q in [s.question(a, b) for a, b in qs] if q]; h = '<section class="card topic" id="%s">\n<h2><span class="n">%s</span>%s</h2>\n<div class="blk">%s</div>' % (sid, fa(T['n']), inl(T['t']), '\n'.join(o))
        if Q: h += '%s<div class="tests">%s<div class="qgrid">%s</div></div>' % ('\n', '' if 'زنجیره' in T['t'] else '<div class="tests-h">تست‌های مبحث %s</div>' % fa(T['n']), ''.join(Q))
        if Q and 'زنجیره' not in T['t']: s.vol.append((len(plain('\n'.join(o))), len(Q)))
        s.B['topics'].append({'id': sid, 't': inl(T['t']), 'c': len(Q), 's': subs})
        return h + '\n</section>'
    def summary(s, T):   # %% عنوان | شماره مبحث‌ها ؛ CASE ، ASK ، + / -
        sid = '%s-s%d' % (s.id, T['n']); secs = []; cur = None
        for l in T['L']:
            if l.startswith('%% '): a, b = [x.strip() for x in l[3:].split('|')]; cur = {'t': a, 'm': b.split(), 'L': [], 'C': []}; secs.append(cur)
            elif l.startswith('CASE '): cur['C'].append({'stem': l[5:].strip(), 'steps': []})
            elif l.startswith('ASK '): cur['C'][-1]['steps'].append({'q': l[4:].strip(), 'opts': []})
            elif cur and cur['C'] and l[:2] in ('+ ', '- '): a, b = split2(l[2:]); cur['C'][-1]['steps'][-1]['opts'].append([a, l[0] == '+', b])
            elif cur is not None: cur['L'].append(l)
            elif l.strip(): die('خط قبل از بخش', l)
        pt = lambda x: re.sub(r'(\d+)\.(\d+)', r'\1٫\2', x).replace('**', '').translate(FA).replace('%', '٪')
        # عددهای چسبیده به حرف لاتین لاتین می‌مانند
        ptx = lambda x: re.sub(r"[A-Za-z][A-Za-z0-9+\-/']*|[^A-Za-z]+", lambda m: m.group(0) if m.group(0)[0].isascii() and m.group(0)[0].isalpha() else pt(m.group(0)), x)
        SQ = {}; o = []
        for i, c in enumerate(secs):
            for k in c['C']:
                k['stem'] = ptx(k['stem'])
                for st in k['steps']:
                    if len(st['opts']) != 4 or sum(x[1] for x in st['opts']) != 1: die('کیس خراب', k['stem'], st['q'])
                    st['q'] = ptx(st['q']); st['opts'] = [[ptx(a), g, ptx(b)] for a, g, b in st['opts']]
                    st['opts'].sort(key=lambda x: not x[1])
            if c['C']: SQ[str(i + 1)] = c['C']
            for y in c['m']:
                if not any(t['id'] == '%s-s%s' % (s.id, y) for t in s.B['topics']): die('مبحث نیست', y)
            a = ''.join('<a class="sgo" href="#%s-s%s">%s</a>' % (s.id, y, 'درسنامهٔ این بخش' if len(c['m']) == 1 else 'درسنامهٔ بخش ' + fa(y)) for y in c['m'])
            o.append('<!-- %s -->\n<div class="ss" style="--c:%s"><div class="ssh"><span class="ic">%s</span><span class="tt">%s</span></div><div class="qz ui" data-sec="%d"></div><div class="static">\n%s\n</div><div class="sft ui">%s</div></div>' % (fa(i + 1), COL[i % len(COL)], fa(i + 1), inl(c['t']), i + 1, Body(s.fig, True).run(c['L']), a))
        s.secs = secs; s.B['topics'].append({'id': sid, 't': inl(T['t']), 'c': 0, 's': []})
        h = '<section class="sumwrap topic" id="%s">\n<div class="sumhero"><b>%s — %s</b>\n<p>کل منیجمنت فصل، با الگوریتم، جدول و دسته‌بندی. اگه فقط همین بخش رو بخونی، چیزی جا نمی‌مونه.</p>\n<div class="modebar"><button data-m="review">مرور سریع</button><button data-m="quiz">حالت تصمیم‌گیری (سوالی)</button></div>\n<div class="legend"><span class="chip dq">تصمیم</span><span class="chip ok">انجام بده</span><span class="chip no">نه / تله</span><span class="chip nm">عدد</span></div>\n</div>\n' % (sid, fa(T['n']), inl(T['t']))
        js = json.dumps(SQ, ensure_ascii=False).replace('</', '<\\/')
        return h + '\n'.join(o) + '\n</section>\n<div class="foot">%s</div>\n\n<script class="sumq" type="application/json" data-root="%s">%s</script>' % (inl(s.m['foot']), sid, js)
    def build(s):
        s.B = {'id': s.id, 'n': fa(s.n), 't': s.m['title'], 'c': 0, 'topics': []}
        o = [s.summary(T) if T['S'] else s.topic(T) for T in s.T]; s.B['c'] = s.show; t = s.B['topics']
        toc = '<nav class="toc">\n<b>فهرست</b>\n<p style="margin:4px 0"><a href="#%s"><b>۰. پیش‌نیاز: چی به چیه؟ (علائم و ویژگی هر تشخیص)</b></a></p>\n<ol>\n' % t[0]['id']
        toc += ''.join('<li><a href="#%s">%s</a></li>\n' % (x['id'], x['t']) for x in t[1:-1]) + '<li><a href="#%s"><b>جمع‌بندی کلی (برای دوران مرور)</b></a></li>\n</ol>\n</nav>' % t[-1]['id']
        s.html = '<article class="chapter" id="%s" data-n="%s">\n\n<div class="chapno">فصل %s</div><h1>%s</h1>\n<div class="sub">%s</div>\n%s\n%s\n</article>' % (s.id, fa(s.n), fa(s.n), inl(s.m['h1']), inl(s.m['sub']), toc, '\n'.join(o))
        s.stat()
        return s
    def stat(s):
        from html.parser import HTMLParser
        class P(HTMLParser):
            def __init__(p): super().__init__(); p.s = []
            def handle_starttag(p, t, a):
                if t not in ('img', 'br'): p.s.append(t)
            def handle_endtag(p, t):
                if t in ('img', 'br'): return
                if not p.s or p.s.pop() != t: die('تگ نامتوازن', t, p.getpos())
        p = P(); p.feed(s.html); assert not p.s, p.s
        ids = re.findall(r' id="([^"]+)"', s.html); assert len(ids) == len(set(ids)), 'id تکراری'
        lv = [sum(q[1] == i for q in s.Q) for i in (1, 2, 3)]
        cs = sum(len(c['C']) for c in s.secs); st = sum(len(k['steps']) for c in s.secs for k in c['C'])
        print(s.id, s.m['title'], '| مبحث', len(s.B['topics']), '| تست', s.show, 'سطح', lv, 'کلید', s.key, '| بخش جمع‌بندی', len(s.secs), 'کیس', cs, 'قدم', st, '| حجم', len(re.sub(r'base64,[^"]+', '', s.html)))
        # نسبت ۱۳ فصل اول: میانگین ۱٫۹۴ تست (بدون کیس زنجیره‌ای) در هر ۱۰۰۰ نویسهٔ درسنامه، بازه ۱٫۶ تا ۲٫۳؛ هر مبحث حدود ۲ + ۱٫۲ برای هر ۱۰۰۰ نویسه
        V = sum(a for a, _ in s.vol); N = sum(b for _, b in s.vol)
        print('   نسبت: %.2f تست در ۱۰۰۰ نویسه (هدف ۱٫۹۴) | هدف کل بدون کیس: %d، الان: %d | مبحث‌ها (الان/هدف): %s' % (1000 * N / V, round(1.94 * V / 1000), N, ' '.join('%d/%.1f' % (b, 2.05 + 1.17 * a / 1000) for a, b in s.vol)))

def add(book, out, srcs):
    g = open(book, encoding='utf8').read()
    i = g.index('window.BOOK=') + 12; B, e = json.JSONDecoder().raw_decode(g[i:])
    C = [Chapter(p).build() for p in srcs]
    for c in C:
        old = next((k for k, b in enumerate(B) if b['id'] == c.id), None)
        if old is None: B.append(c.B)
        else: B[old] = c.B
    g = g[:i] + json.dumps(B, ensure_ascii=False).replace('</', '<\\/') + g[i + e:] if '<\\/' in g[i:i + e] else g[:i] + json.dumps(B, ensure_ascii=False) + g[i + e:]
    for c in C:
        a = g.find('<article class="chapter" id="%s"' % c.id)
        if a >= 0: z = g.index('</article>', a) + 10; g = g[:a] + c.html + g[z:]
        else: z = g.rindex('</article>') + 10; g = g[:z] + '\n\n' + c.html + g[z:]
    open(out, 'w', encoding='utf8').write(g); print('ok', len(B), 'فصل')
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['check']: Chapter(a[1]).build()
    elif a[:1] == ['add']: add(a[1], a[2], a[3:])
    else: sys.exit(__doc__)
