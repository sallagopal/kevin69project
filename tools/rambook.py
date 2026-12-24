#!/usr/bin/env python3
"""کتاب رمز هر درس در کتابخونه، از روی مبحث‌های تمام‌شدهٔ زنجیرهٔ رمز (شاخهٔ ramz).
tools/ramz.py با تمام شدن هر مبحث خودش publish را صدا می‌زند؛ دستی: REF_PIN=… python3 tools/ramz.py book ID
کتاب با رمز شخصی در بخش مخفی و قفسهٔ «رمزها» می‌رود. قالب: rambook.html، فونت: rambook-fonts.css.
مشخصات کتاب (اختیاری) در queue.json، کلید "book": {"id","title","color","icon","path"}. شناسه و key هیچ‌وقت عوض نمی‌شوند، چون پیشرفت مرور به آن‌ها بسته است.
زیر هر رمز تأیید، رد و دلیل رد هست و «کپی ردها» متن ردها را با شناسهٔ خونه‌ها می‌دهد. نظرها در localStorage با کلید ramz-ID-vote می‌مانند و با اثر انگشت متن رمز (data-h) بسته‌اند؛ رمزی که عوض شود دوباره بی‌نظر می‌شود.
نکته‌های کم‌سؤال (b/ID/low.json و کلید low در queue.json، با ramz.py low) ته هر مبحث در یک بخش بسته می‌آیند و در «مرور امروز» نیستند؛ شناسه و data-h آن‌ها عوض نمی‌شود.
هر بار کل کتاب از نو ساخته می‌شود، پس اگر دو چت هم‌زمان تمام کنند چیزی جا نمی‌ماند.
"""
import colorsys, hashlib, html, json, os, re, subprocess, sys, tempfile
import ramz, sums
HERE = os.path.dirname(os.path.abspath(__file__)); fa = ramz.fa
RUN = re.compile(r'[A-Za-z0-9](?:[A-Za-z0-9 /.+\-≥≤%]*[A-Za-z0-9%])?')
def esc(s):
    out, p = [], 0
    for m in RUN.finditer(s):
        if re.search('[A-Za-z≥≤%]', m[0]): out += [html.escape(s[p:m.start()]), '<bdi dir="ltr">', html.escape(m[0]), '</bdi>']; p = m.end()
    return ''.join(out) + html.escape(s[p:])
def points(t): return '<ul class="matn">' + ''.join('<li>' + esc(x.strip().rstrip('.')) + '</li>' for x in re.split(r'(?<=[^0-9])\.\s+', t) if x.strip()) + '</ul>' if t else ''
def palette(color):
    """رنگ‌های روز و شب از روی یک رنگ اصلی"""
    h, l, s = colorsys.rgb_to_hls(*(int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)))
    c = lambda L, S: '#%02x%02x%02x' % tuple(round(255 * x) for x in colorsys.hls_to_rgb(h, L, S))
    s = max(.3, min(s, .6)); w = {'ramz': ('#fff1cf', '#352a10'), 'ramzl': ('#e9c877', '#6d5519'), 'ramzi': ('#6a4700', '#f3cf7c'), 'no': ('#a83a2a', '#f09a88'), 'nobg': ('#fbe5e0', '#40201a')}
    L = dict(paper=c(.965, .22), card='#ffffff', ink=c(.12, .16), mute=c(.39, .1), line=c(.87, .15), hue=c(.36, s), ban=c(.36, s), onb='#ffffff', huebg=c(.93, .5), on='#ffffff', **{k: v[0] for k, v in w.items()})
    D = dict(paper=c(.075, .16), card=c(.12, .16), ink=c(.92, .2), mute=c(.66, .1), line=c(.2, .16), hue=c(.77, .6), ban=c(.29, .4), onb=c(.96, .6), huebg=c(.18, .32), on=c(.1, .4), **{k: v[1] for k, v in w.items()})
    return tuple(''.join(f'--{k}:{v};' for k, v in d.items()) for d in (L, D))
def meta(i, Q):
    b = Q.get('book', {}); c = '#%02x%02x%02x' % tuple(round(255 * x) for x in colorsys.hls_to_rgb(int(hashlib.md5(i.encode()).hexdigest()[:4], 16) / 65536, .4, .45))
    return dict(id=b.get('id', i + '-mnemonics'), title=b.get('title', Q['title']), shelf='رمزها', color=b.get('color', c), icon=b.get('icon', 'book'), path=b.get('path', i + '-mnemonics.html'), rz=1)
def make(i):
    """(صفحه، مشخصات) از تازه‌ترین شاخهٔ ramz؛ اگر هنوز مبحثی تمام نشده None"""
    cache = f'{ramz.WORK}/{i}/.cache'; os.makedirs(cache, exist_ok=True)
    with ramz.Tree() as w:
        G = ramz.unpack(ramz.B(w, i) + '/guide.bin', cache); Q = json.loads(G['queue.json']); T = []; LOW = set((ramz.rj(ramz.B(w, i) + '/low.json') or {}).get('slots', []))
        for q in Q['topics']:
            O = ramz.out(w, i, q['n'], cache); C = ramz.cells(q, O)
            if C and len(O['slots']) >= len(C): T.append((q, O['slots']))
    if not T: return None
    groups = list(dict.fromkeys(q.get('group', '') for q, _ in T)); body, toc, n, z, m = [], [], 0, 0, meta(i, Q)
    for g in groups:
        if g: body.append(f'<h2 class="grp">{esc(g)}</h2>'); toc.append(f'<h3>{esc(g)}</h3>')
        for q, S in T:
            if q.get('group', '') != g: continue
            cards, links, rest, lows = [], [], [], []
            for k, s in enumerate(S, 1):
                if not s.get('ramz'): rest.append(s); continue
                d = f"t{q['n']}-{k}"; ok = s['state'] == 'ok'; no = s['slot']; low = no in LOW
                (lows if low else cards).append(f'<article class="r" id="{d}" data-h="{hashlib.sha1(s["ramz"].encode()).hexdigest()[:8]}"{" data-ok" if ok else ""}{" data-low" if low else ""}><header><span class="no">{no}</span><h3>{esc(s["q"])}</h3>{"" if ok else "<span class=chip>ضعیف</span>"}</header>{points(s["text"])}<div class="ramz"><p>«{esc(s["ramz"].strip("«»"))}»</p></div><div class="kelid"><b>کلید: </b>{esc(s["key"])}</div></article>')
                links.append(f'<a href="#{d}"{" class=dim" if low else ""}>{no}. {esc(s["q"])}</a>')
            n += len(cards) + len(lows); z += len(lows); free = q.get('low', []); k = len(lows) + len(free)
            lo = f'<details class="low"><summary>{fa(k)} نکتهٔ کم‌سؤال</summary><div class="cards">{"".join(lows)}</div>' + (points('. '.join(s['text'].rstrip('.') for s in free)) if free else '') + '</details>' if k else ''
            r = '<p class="rest">بدون رمز، چون خودش جوابه: ' + '؛ '.join(esc(s['q'] + ' ' + s['text'].rstrip('.')) for s in rest) + '.</p>' if rest else ''
            body.append(f'<section class="chap" id="c{q["n"]}" data-t="{html.escape(q["title"])}"><div class="ban"><span class="n">{fa(q["n"])}</span><h2>{esc(q["title"])}</h2><span class="c">{fa(len(cards))} رمز</span></div><div class="cards">{"".join(cards)}</div>{r}{lo}</section>')
            toc.append(f'<details><summary>{fa(q["n"])}. {esc(q["title"])}</summary>{"".join(links)}</details>')
    a = len(Q['topics']); m['sub'] = f'{fa(a)} مبحث · {fa(n)} رمز' if len(T) == a else f'{fa(len(T))} مبحث از {fa(a)} · {fa(n)} رمز'
    sub = f'{fa(n)} رمز از {fa(len(T))} مبحث.' + ('' if len(T) == a else f' {fa(a - len(T))} مبحث دیگه هنوز ساخته نشدن و هر کدوم تموم بشه خودش این‌جا میاد.')
    if z: sub += f' {fa(z)} رمزِ کم‌سؤال ته هر مبحث جمع شدن و توی مرور نمیان.'
    t = open(HERE + '/rambook.html', encoding='utf8').read(); L, D = palette(m['color'])
    for x, y in (('__FONTS__', open(HERE + '/rambook-fonts.css', encoding='utf8').read()), ('__LIGHT__', L), ('__DARK__', D), ('__TITLE__', html.escape(m['title'])), ('__KEY__', 'ramz-' + i), ('__ID__', i), ('__SUB__', sub), ('__BODY__', '\n'.join(body)), ('__TOC__', ''.join(toc))): t = t.replace(x, y)
    return t, m
def publish(i):
    said = []
    def f(w):
        r = make(i)
        if not r: said.append('هنوز مبحث تمام‌شده‌ای نیست'); return None
        t, m = r; lock = [sys.executable, w + '/tools/lock.py']; pin = os.environ['REF_PIN']
        H = json.loads(subprocess.run(lock + ['list-hidden', pin], check=True, capture_output=True, text=True).stdout); old = next((b for b in H if b['id'] == m['id']), None)
        if old and not old.get('rz'): sys.exit(f"کتابی با شناسهٔ {m['id']} از قبل در کتابخونه هست که زنجیره نساخته؛ برای این‌که رویش نوشته نشود، در queue.json برای book شناسهٔ دیگری بگذار")
        # قفل‌شده به خواستهٔ Salla (2026-12-24) برای همهٔ درس‌ها: کتاب نو فقط مخفی و فقط با رمز شخصی؛ کتاب رمز قدیمیِ قفسهٔ عمومی سر جاش می‌ماند. بدون حرف خودش عوض نشود
        if any(b['id'] == m['id'] and not b.get('rz') for b in json.load(open(w + '/books.json', encoding='utf8'))['books']): sys.exit(f"کتابی با شناسهٔ {m['id']} در قفسهٔ عمومی هست؛ کتاب نو باید مخفی بماند. در queue.json برای book شناسهٔ دیگری بگذار")
        p = tempfile.mkdtemp() + '/' + m['path']; open(p, 'w', encoding='utf8').write(t)
        subprocess.run(lock + ['add-hidden', pin, p, json.dumps(m, ensure_ascii=False)], check=True); said.append(f"کتاب «{m['title']}» در کتابخونه تازه شد: {m['sub']}"); return f"{m['title']}: {m['sub']}"
    sums.retry(f); print(said[-1])
if __name__ == '__main__': publish(sys.argv[1])
