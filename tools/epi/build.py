#!/usr/bin/env python3
"""کتاب «اپیدمیولوژی» (درسنامهٔ رپید به‌روزشده + تست‌های QB) را با همهٔ ابزارهای نورولوژی می‌سازد. خواهرِ tools/gi/build.py است.
  python3 tools/epi/build.py NEURO.html SRC_DIR OUT.html
NEURO نسخهٔ روز کتاب نورولوژی (باز شده با lock.py decrypt)، SRC_DIR پوشهٔ بستهٔ کاری (ch/NN.gi و fig/*.jpg).
متن فصل‌ها با یک نشانه‌گذاری ساده نوشته می‌شود (راهنما: GUIDE.md داخل بستهٔ refs/epi-book) و این‌جا به همان
ساختار و نام کلاس‌های کتاب نورولوژی تبدیل می‌شود؛ پس اسکریپت ابزارها بدون تغییر کار می‌کند. پوسته: tools/epi/skin.css"""
import base64, glob, html, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FA = lambda x: str(x).translate(str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹'))
PREFIX = 'epi-book:v1:'
NCH = 59
TITLE = 'اپیدمیولوژی'
OPT = ['الف', 'ب', 'ج', 'د']
SUMC = ['#0f8a74', '#d9603b', '#b8860b', '#2f86b8', '#8a5bd6', '#c2478a', '#5a8f3c', '#d98a1f']
BRC = ['#0f8a74', '#d9603b', '#b8860b', '#7a5bd0']

LAT = re.compile(r'(?<![A-Za-z0-9])([0-9]*[A-Za-zµμαβγ][A-Za-z0-9µμαβγ%+\-/=.<>]*(?: [A-Za-z0-9µμαβγ%+\-/=.<>]+)*)')


def bdi(t):
    def f(m):
        s = m.group(1); tail = ''
        while s and s[-1] in '.-/=':
            tail = s[-1] + tail; s = s[:-1]
        return ('<bdi class="nwr">' if len(s) <= 26 else '<bdi>') + s + '</bdi>' + tail   # کلمهٔ کوتاه لاتین وسط خط نمی‌شکند
    return LAT.sub(f, t)


def inl(s):
    """متن یک خط: **بولد**، {100} = برچسب «۱۰۰٪ امتحانی»، و کلمه‌های لاتین داخل bdi."""
    s = html.escape(s.strip(), quote=False)
    parts = re.split(r'(\*\*.+?\*\*|\{100\})', s)
    out = []
    for p in parts:
        if p == '{100}':
            out.append('<span class="x100">۱۰۰٪ امتحانی</span>')
        elif p.startswith('**') and p.endswith('**') and len(p) > 4:
            out.append('<b>' + bdi(p[2:-2]) + '</b>')
        else:
            out.append(bdi(p))
    return ''.join(out)


def plain(s):
    return re.sub(r'\s+', ' ', re.sub('<[^>]+>', '', s)).strip()


class Figs:
    def __init__(self, d): self.d = d; self.n = 0
    def tag(self, name, cap, ch):
        p = os.path.join(self.d, 'fig', name + '.jpg')
        b = open(p, 'rb').read()
        from struct import unpack
        w = h = 0
        i = 2
        while i < len(b):                       # اندازهٔ JPEG
            if b[i] != 0xFF: break
            mk = b[i + 1]; ln = unpack('>H', b[i + 2:i + 4])[0]
            if mk in (0xC0, 0xC1, 0xC2): h, w = unpack('>HH', b[i + 5:i + 9]); break
            i += 2 + ln
        self.n += 1
        return ('<figure class="fig ui" data-fid="%s-%d"><button aria-label="بزرگ کردن شکل" class="fig-b" type="button">'
                '<img decoding="async" alt="" data-src="data:image/jpeg;base64,%s" height="%d" width="%d"/></button>'
                '<figcaption>%s</figcaption></figure>') % (ch, self.n, base64.b64encode(b).decode(), h, w, inl(cap))


def flow(lines, title):
    """#FLOW: [گره]  [=نتیجه]  [!اقدام قطعی]  { برچسب شاخه … }  ؛ شاخه‌های پشت‌سرهم کنار هم می‌نشینند."""
    pos = [0]

    def seq():
        items = []
        while pos[0] < len(lines):
            l = lines[pos[0]].strip()
            if not l: pos[0] += 1; continue
            if l == '}': break
            if l.startswith('{'):
                brs = []
                while pos[0] < len(lines) and lines[pos[0]].strip().startswith('{'):
                    lab = lines[pos[0]].strip()[1:].strip(); pos[0] += 1
                    body = seq()
                    assert pos[0] < len(lines) and lines[pos[0]].strip() == '}', ('شاخهٔ بسته‌نشده', title, lab)
                    pos[0] += 1
                    while pos[0] < len(lines) and not lines[pos[0]].strip(): pos[0] += 1
                    brs.append((lab, body))
                items.append(('sp', brs)); continue
            assert l.startswith('[') and l.endswith(']'), ('خط ناشناس در فلوچارت', title, l)
            t = l[1:-1].strip(); k = ''
            if t[:1] in '=!': k = {'=': ' res', '!': ' stop'}[t[0]]; t = t[1:].strip()
            items.append(('st', k, t)); pos[0] += 1
        return items

    def out(items):
        h = []
        for i, it in enumerate(items):
            if i: h.append('<li aria-hidden="true" class="ar">▼</li>')
            if it[0] == 'st':
                h.append('<li class="st%s">%s</li>' % (it[1], inl(it[2])))
            else:
                h.append('<li class="sp"><ul class="brs n%d">%s</ul></li>' % (len(it[1]), ''.join(
                    '<li class="brn" style="--b:%s"><span class="lb">%s</span><ul class="flow">%s</ul></li>' % (BRC[j % len(BRC)], inl(lab), out(body))
                    for j, (lab, body) in enumerate(it[1]))))
        return ''.join(h)

    items = seq()
    assert pos[0] == len(lines), ('آکولاد اضافه', title)
    return '<div class="algo"><p class="t">%s</p><ul class="flow bf">%s</ul></div>' % (inl(title), out(items))


def table(lines, title):
    rows = [[c.strip() for c in l.split('|')] for l in lines if l.strip()]
    n = max(len(r) for r in rows)
    h = '<div class="tw c%d%s"><table>' % (n, ' long' if len(rows) > 9 else '')
    if title: h += '<caption>%s</caption>' % inl(title)
    for i, r in enumerate(rows):
        r = r + [''] * (n - len(r))
        h += '<tr>' + ''.join(('<th>%s</th>' if i == 0 else '<td>%s</td>') % inl(c) for c in r) + '</tr>'
    return h + '</table></div>'


BOX = {'دام': ('dam', 'دام'), 'امتحانی': ('note hot', '۱۰۰٪ امتحانی'), 'نکته': ('note tip', 'نکته'), 'یادآوری': ('note tip', 'یادآوری'), 'تغییر': ('note tip chg', 'تغییر منبع ۱۴۰۵')}


def blocks(lines, ctx, summ=False):
    """بدنهٔ یک بخش: پاراگراف، بولت، کادر، جدول، فلوچارت، شکل (و در جمع‌بندی: گره، شاخه، کارت، کارت خودسنجی)."""
    h = []; i = 0; ul = None; rcs = []; cds = []

    def close():
        nonlocal ul, rcs, cds
        if ul is not None:
            def r(items):
                return '<ul>' + ''.join('<li>%s%s</li>' % (t, r(s) if s else '') for t, s in items) + '</ul>'
            h.append(r(ul)); ul = None
        if cds:
            h.append('<div class="cds">' + ''.join('<div class="cd"><h4>%s</h4><p>%s</p></div>' % c for c in cds) + '</div>'); cds = []
        if rcs:
            h.append('<p>اول جواب رو توی ذهنت بگو، بعد روی کارت بزن.</p><p class="rcb ui"><button type="button" data-rc="1">باز کردن همه</button></p>' + ''.join(rcs)); rcs = []

    while i < len(lines):
        l = lines[i].rstrip(); s = l.strip(); i += 1
        if not s: close(); continue
        if s.startswith('-- '):
            assert ul, ('زیربولت بدون بولت', s); ul[-1][1].append((inl(s[3:]), [])); continue
        if s.startswith('- '):
            if ul is None: close(); ul = []
            ul.append((inl(s[2:]), [])); continue
        if s.startswith('#TAB') or s.startswith('#FLOW'):
            close(); j = i
            while lines[j].strip() != '#/': j += 1
            ttl = s.split(None, 1)[1] if ' ' in s else ''
            h.append((table if s.startswith('#TAB') else flow)(lines[i:j], ttl)); i = j + 1; continue
        if s.startswith('#FIG '):
            close(); a = [x.strip() for x in s[5:].split('|', 1)]
            h.append(ctx['figs'].tag(a[0], a[1] if len(a) > 1 else '', ctx['ch'])); continue
        if s.startswith('#CARD '):
            if not cds: close()
            a = s[6:].split('::', 1); cds.append((inl(a[0]), inl(a[1]))); continue
        if s.startswith('#RC '):
            if not rcs: close()
            a = s[4:].split('=>', 1); b = a[1].split('|')
            lk = ' <a class="sgo in" href="#%s-%s">درسنامه</a>' % (ctx['ch'], b[1].strip()) if len(b) > 1 else ''
            rcs.append('<details class="rc"><summary>%s</summary><p>%s%s</p></details>' % (inl(a[0]), inl(b[0]), lk)); continue
        if s.startswith('#BR '):
            close(); cols = []
            for part in s[4:].split('||'):
                k, rest = part.strip().split(':', 1); lab, txt = rest.split('=>', 1)
                cols.append('<div><span class="lb %s">%s</span><p class="nd %s">%s</p></div>' % (k[0], inl(lab), 'ok' if k.endswith('+') else '', inl(txt)))
            h.append('<div class="br">' + ''.join(cols) + '</div>'); continue
        if summ and s[:1] == '>':
            close(); m = re.match(r'>([+?]?)\s*(.*)', s)
            h.append('<p class="nd %s">%s</p>' % ({'+': 'ok', '?': 'dq', '': ''}[m.group(1)], inl(m.group(2)))); continue
        if s.startswith('!'):
            close(); k, _, t = s[1:].partition(' ')
            assert k in BOX, ('کادر ناشناس', s)
            h.append('<div class="%s"><span class="l">%s</span>%s</div>' % (BOX[k][0], BOX[k][1], inl(t))); continue
        if s.startswith('$ '):
            close(); h.append('<p class="lab" dir="ltr">%s</p>' % html.escape(s[2:], quote=False)); continue
        assert not s.startswith('#'), ('دستور ناشناس', s)
        close(); h.append('<p>%s</p>' % inl(s))
    close()
    return ''.join(h)


def question(head, lines, cid, seq, newk, figs):
    a = [x.strip() for x in head.split('|')]
    orig, srcx, key = a[0], a[1], a[2]
    new = orig == '+'
    stem = []; opts = []; exp = []; expl = []; fig = ''
    for l in lines:
        s = l.strip()
        if not s: continue
        m = re.match(r'(الف|ب|ج|د)\)\s*(.*)', s)
        if s.startswith('=q '): exp.append('<span class="fromqb">از پاسخ QB</span> ' + inl(s[3:]))
        elif s.startswith('=- '): expl.append(inl(s[3:]))
        elif s.startswith('= '): exp.append(inl(s[2:]))
        elif s.startswith('#FIG '):
            x = [y.strip() for y in s[5:].split('|', 1)]; fig = figs.tag(x[0], x[1] if len(x) > 1 else '', cid)
        elif m and not exp and not expl and (opts or m.group(1) == 'الف'):
            assert m.group(1) == OPT[len(opts)], ('ترتیب گزینه‌ها', head, s); opts.append(inl(m.group(2)))
        elif s.startswith('$ '): stem.append('<span class="lab" dir="ltr">%s</span>' % html.escape(s[2:], quote=False))
        else:
            assert not opts, ('متن بعد از گزینه‌ها', head, s); stem.append(inl(s))
    assert len(opts) == 4 and key in OPT and exp, ('سؤال ناقص', head)
    qid = '%s-%s' % (cid, 'n%d' % newk if new else 'o' + orig)
    tag = '<span class="tag nw">%s</span>' % inl(srcx or 'طراحی‌شده') if new else '<span class="tag src">%s</span>' % inl(srcx)
    h = ('<article class="q" data-a="%d" id="%s"><div class="q-top"><span class="qn">%s</span>%s'
         '<button aria-label="نشان‌دار کردن این تست" aria-pressed="false" class="star ui" title="نشان‌دار کردن" type="button"></button></div>'
         '<p class="q-stem">%s</p>%s<ul class="opts">%s</ul><div class="exp">%s%s</div>'
         '<div class="key"><span class="kl">پاسخ</span>%s</div></article>') % (
        OPT.index(key), qid, FA(seq), tag, ' '.join(stem), fig,
        ''.join('<li>%s) %s</li>' % (OPT[i], o) for i, o in enumerate(opts)),
        ''.join('<p>%s</p>' % e for e in exp), '<ul>%s</ul>' % ''.join('<li>%s</li>' % e for e in expl) if expl else '',
        ''.join('<span class="k%s">%s</span>' % (' on' if o == key else '', o) for o in OPT))
    return qid, h


def chapter(path, figs_dir):
    L = open(path, encoding='utf8').read().split('\n')
    m = re.match(r'#C\s+(\d+)\s*\|\s*(.*?)\s*\|\s*(.*)', L[0]); assert m, 'خط اول باید #C باشد'
    n, title, meta = int(m.group(1)), m.group(2), m.group(3)
    cid = 'c%d' % n
    ctx = {'ch': cid, 'figs': Figs(figs_dir)}
    # --- تکه‌تکه کردن به مبحث / زیرمبحث / سؤال / جمع‌بندی
    topics = []; summ = None; cur = None; i = 1; seq = 0; newk = 0
    def grab(i):
        j = i
        infl = False
        while j < len(L):
            s = L[j].strip()
            if s.startswith('#TAB') or s.startswith('#FLOW'): infl = True
            elif s == '#/': infl = False
            elif not infl and re.match(r'#(T|H|Q|SUM|S)\b', s): break
            j += 1
        return j
    while i < len(L):
        s = L[i].strip()
        if not s: i += 1; continue
        if s.startswith('#T '):
            topics.append({'t': s[3:].strip(), 'blks': []}); cur = None; i += 1
            j = grab(i)
            if any(x.strip() for x in L[i:j]):
                cur = {'t': None, 'body': L[i:j], 'qs': []}; topics[-1]['blks'].append(cur)
            i = j; continue
        if s.startswith('#H '):
            j = grab(i + 1); cur = {'t': s[3:].strip(), 'body': L[i + 1:j], 'qs': []}
            topics[-1]['blks'].append(cur); i = j; continue
        if s.startswith('#Q '):
            j = grab(i + 1); seq += 1
            head = s[3:]
            if head.split('|')[0].strip() == '+': newk += 1
            qid, qh = question(head, L[i + 1:j], cid, seq, newk, ctx['figs'])
            cur['qs'].append((qid, qh)); i = j; continue
        if s == '#SUM':
            summ = {'secs': []}; i += 1; break
        raise AssertionError(('دستور بی‌جا', s))
    while summ is not None and i < len(L):
        s = L[i].strip()
        if not s: i += 1; continue
        assert s.startswith('#S '), ('در جمع‌بندی فقط #S', s)
        a = [x.strip() for x in s[3:].split('|')]
        j = i + 1
        infl = False
        while j < len(L):
            x = L[j].strip()
            if x.startswith('#TAB') or x.startswith('#FLOW'): infl = True
            elif x == '#/': infl = False
            elif not infl and x.startswith('#S '): break
            j += 1
        summ['secs'].append({'t': a[0], 'ref': a[1] if len(a) > 1 else '', 'body': L[i + 1:j]}); i = j

    # --- HTML
    H = []; book = {'id': cid, 'n': FA(n), 't': title, 'c': seq, 'topics': []}
    H.append('<section class="chapter" data-n="%s" id="%s"><header class="chapter-head"><span class="chn ui" aria-hidden="true">%s</span>'
             '<h1>فصل %s: %s</h1><p class="meta">%s</p></header>' % (FA(n), cid, FA('%02d' % n), FA(n), inl(title), inl(meta)))
    chips = ['<a class="chip csum" href="#%s-sum">جمع‌بندی فصل</a>' % cid] if summ else []
    body = []
    for ti, tp in enumerate(topics, 1):
        tid = '%s-t%d' % (cid, ti); bt = {'id': tid, 't': tp['t'], 'c': 0, 's': []}
        chips.append('<a class="chip" href="#%s">%s</a>' % (tid, inl(tp['t'])))
        body.append('<section class="topic" id="%s"><h2>%s</h2>' % (tid, inl(tp['t'])))
        si = 0
        for b in tp['blks']:
            hid = ''
            if b['t']:
                si += 1; hid = '%s-s%d' % (tid, si); bt['s'].append({'id': hid, 't': b['t']})
                pre = ' data-pre="%s"' % b['qs'][0][0] if b['qs'] else ''
                body.append('<div class="blk"><h3%s id="%s">%s</h3>%s</div><div class="ckp ui" data-s="%s"></div>' % (pre, hid, inl(b['t']), blocks(b['body'], ctx), hid))
            else:
                body.append('<div class="blk">%s</div>' % blocks(b['body'], ctx))
            if b['qs']:
                bt['c'] += len(b['qs'])
                body.append('<div class="tests"><p class="th">تست‌های این قسمت</p><div class="qgrid">%s</div></div>' % ''.join(q for _, q in b['qs']))
        body.append('</section>'); book['topics'].append(bt)
    if summ:
        sid = cid + '-sum'
        nav = ''.join('<a class="chip" href="#%s-%d" style="--c:%s">%s</a>' % (sid, k, SUMC[(k - 1) % len(SUMC)], inl(x['t'])) for k, x in enumerate(summ['secs'], 1))
        body.append('<section class="topic sumtop" id="%s"><div class="shero"><h2>جمع‌بندی فصل %s: %s</h2><p>نکته‌های درسنامه و تست‌های این فصل، برای مرور سریع قبل از آزمون.</p></div><nav class="chips ui snv">%s</nav>' % (sid, FA(n), inl(title), nav))
        for k, x in enumerate(summ['secs'], 1):
            ft = '<div class="sft ui"><a class="chip" href="#%s-%s">درسنامهٔ این بخش</a></div>' % (cid, x['ref']) if x['ref'] else ''
            body.append('<div class="ss" style="--c:%s"><h3 class="ssh" id="%s-%d"><span class="ic ui">%s</span><span class="tt">%s</span></h3><div class="blk sb">%s</div>%s</div>' % (
                SUMC[(k - 1) % len(SUMC)], sid, k, FA(k), inl(x['t']), blocks(x['body'], ctx, True), ft))
        body.append('</section>'); book['topics'].append({'id': sid, 't': 'جمع‌بندی فصل', 'c': 0, 's': []})
    H.append('<nav class="chips ui">%s</nav>' % ''.join(chips)); H += body; H.append('</section>')
    stats = {'q': seq, 'new': newk, 'dam': sum(x.count('class="dam"') for x in body), 'flow': sum(x.count('class="algo"') for x in body)}
    return n, ''.join(H), book, stats


COVER_ART = ('<svg class="gi-art ui" viewBox="0 0 400 300" preserveAspectRatio="xMidYMid slice" aria-hidden="true">'
             '<path class="a1" d="M-20 250C60 250 80 240 120 200S170 70 210 70s60 110 100 150 70 30 130 30"/>'
             '<path class="a2" d="M-20 268C70 268 96 256 132 214S176 96 210 96s52 96 92 136 76 36 138 36"/>'
             '<circle class="a3" cx="210" cy="70" r="5"/><circle class="a3" cx="120" cy="200" r="5"/><circle class="a3" cx="310" cy="220" r="5"/></svg>')


def main():
    neuro, src, dst = sys.argv[1:4]
    n = open(neuro, encoding='utf8').read(); n = re.sub(r'<!--iq-->.*?<!--/iq-->', '', n, flags=re.S)
    chs = sorted(glob.glob(os.path.join(src, 'ch', '[0-9][0-9].gi')))
    built = [chapter(p, src) for p in chs]
    BOOK = [b for _, _, b, _ in built]
    tq = sum(s['q'] for *_, s in built); tn = sum(s['new'] for *_, s in built)
    td = sum(s['dam'] for *_, s in built); tf = sum(s['flow'] for *_, s in built)
    cover = ('<header class="cover gi-cover">%s<div class="cv-in"><p class="cv-kick">درسنامهٔ رپید · تست‌های QB</p><h1 class="cv-title">اپیدمیولوژی</h1>'
             '<p class="cv-ed">به‌روز با تغییرات منبع ۱۴۰۵</p><p class="cv-sub">بیماری‌های واگیر، غیرواگیر و سرطان‌ها؛ درسنامهٔ روان، دام‌ها و تست‌های میکروطبقه‌بندی‌شده</p>'
             '<div class="cv-stats"><div><b>%s</b><span>فصل</span></div><div><b>%s</b><span>تست</span></div><div><b>%s</b><span>دام</span></div><div><b>%s</b><span>الگوریتم</span></div></div>'
             '</div></header>') % (COVER_ART, FA(len(built)) + (' از ' + FA(NCH) if len(built) < NCH else ''), FA(tq), FA(td), FA(tf))
    notes = ('<section class="notes"><details><summary>راهنمای کتاب</summary><div class="preface">'
             '<p>درسنامهٔ این کتاب همان «درسنامهٔ رپید اپیدمیولوژی» است که با فایل تغییرات ۱۴۰۵ به‌روز و روان‌نویسی شده؛ مطلبی به آن اضافه یا از آن کم نشده. تست‌ها از «QB اپیدمیولوژی» آمده‌اند و هر تست زیر همان ریزمبحث خودش نشسته. آمار حیاتی در این کتاب نیست.</p>'
             '<p><span class="dam" style="display:inline;padding:0 .4em"><span class="l" style="margin:0">دام</span></span> جایی که اگر سؤال شود احتمال اشتباه بالاست. '
             '<span class="x100">۱۰۰٪ امتحانی</span> نکته‌هایی که خود کتاب با همین برچسب مشخص کرده. '
             '<span class="note tip chg" style="display:inline;padding:0 .4em"><span class="l" style="margin:0">تغییر منبع ۱۴۰۵</span></span> مطلبی که از فایل تغییرات آمده. زیر پاسخ بعضی تست‌ها یک خط «از پاسخ QB» هست: یعنی درسنامهٔ رپید آن نکته را نداشته و فقط دلیل کلید از خود QB آورده شده.</p>'
             '</div></details></section>')
    toc = '<section class="toc-sec" id="toc"><h2 class="sec-h">فهرست فصل‌ها<small>روی هر فصل بزن تا مباحثش باز شود</small></h2><div class="tocl" id="tocl"></div></section>'
    a = n.index('<header class="cover">'); b = n.rindex('</main>')
    o = n[:a] + cover + '\n<main class="page">\n' + notes + toc + ''.join(h for _, h, _, _ in built) + '\n' + n[b:]
    # فهرست کتاب
    m = re.search(r'window\.BOOK=\[.*?\];', o, re.S); assert m
    o = o[:m.start()] + 'window.BOOK=' + json.dumps(BOOK, ensure_ascii=False).replace('</', '<\\/') + ';' + o[m.end():]
    assert o.count('neuro-book:v1:') >= 3; o = o.replace('neuro-book:v1:', PREFIX)
    def r1(x, y, k=1):
        nonlocal o
        assert o.count(x) == k, (x[:60], o.count(x)); o = o.replace(x, y)
    r1('<div class="dr-top"><b>نورولوژی</b>', '<div class="dr-top"><b>%s</b>' % TITLE)
    o = re.sub(r'<title>.*?</title>', '<title>%s</title>' % TITLE, o, count=1, flags=re.S)
    # نگه داشتن جا موقع چرخاندن گوشی وقتی «سؤال قبل از متن» یا نوت زیر چشم است (همان اصلاح tools/atropine)
    r1("function pt(){var x=innerWidth/2,y=Math.round(innerHeight*0.3),r=null;", "function pt(){for(var i=0,Y=[.3,.4,.2,.5,.1,.65],a;i<Y.length;i++)if((a=pt1(Math.round(innerHeight*Y[i]))))return a;return null}\nfunction pt1(y){var x=innerWidth/2,r=null;")
    r1("if(!e||!e.closest||e.closest('.ui,#drawer,#scrim'))return null;", "if(!e||!e.closest||!e.closest('main')||(e.closest('.ui')&&!e.closest('.pre,.unote')))return null;")
    r1("var a=pt();if(!a)return;", "var a=pt();if(!a){A=null;return}")
    # «سؤال قبل از متن»: صورت سؤال و گزینه‌ها با همان چیدمان (خط آزمایش و کلمهٔ لاتین) می‌آیند، نه متن خام
    r1("p.textContent=plain(t.el.querySelector('.q-stem').textContent)", "p.innerHTML=t.el.querySelector('.q-stem').innerHTML")
    r1("li.textContent=plain(o.textContent);\n    li.addEventListener('click',function(){if(t.el.classList.contains('answered'))return;setAnswer(t,i)})", "li.innerHTML=o.innerHTML;\n    li.addEventListener('click',function(){if(t.el.classList.contains('answered'))return;setAnswer(t,i)})")
    # پوسته
    skin = open(os.path.join(HERE, 'skin.css'), encoding='utf8').read()
    k = o.index('</style>', o.index('<style id="lux">')) + len('</style>')
    o = o[:k] + '\n<style id="giSkin">\n' + skin + '\n</style>' + o[k:]
    open(dst, 'w', encoding='utf8').write(o)
    print('ok: %d فصل، %d تست (%d طراحی‌شده)، %d دام، %d الگوریتم، %.1f مگ' % (len(built), tq, tn, td, tf, len(o.encode()) / 1e6))


if __name__ == '__main__':
    main()
