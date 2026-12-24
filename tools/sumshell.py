#!/usr/bin/env python3
"""پوستهٔ مشترک کتاب‌های قفسهٔ «جمع‌بندی»: جلد مخصوص هر کتاب، فهرست با آیکون، هایلایت، «خودت رو بسنج».
متن فصل‌ها دست نمی‌خورد؛ فقط دور آن عوض می‌شود. sums.py و sumcopy.py هنگام ساخت خودشان این را می‌زنند.
  REF_PIN='رمز شخصی' python3 tools/sumshell.py            همهٔ کتاب‌ها را با پوستهٔ فعلی دوباره می‌سازد (فقط آن‌هایی که عوض می‌شوند)
  REF_PIN=… python3 tools/sumshell.py nephro-sum …         فقط همین‌ها
  REF_PIN=… python3 tools/sumshell.py -o DIR [ID …]        فقط می‌سازد و در DIR می‌گذارد
  REF_PIN=… python3 tools/sumshell.py -w IN OUT ID TITLE COLOR   یک صفحهٔ خام را می‌پوشاند (sums.py این را صدا می‌زند)
برای عوض کردن ظاهر یا رفتار: فقط tools/sumshell/shell.css، shell.js و motifs.py را عوض کن و همین دستور را بزن.
"""
import html as H, json, os, re, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); DIR = os.path.join(HERE, 'sumshell')
sys.path[:0] = [HERE, DIR]
import motifs
fa = lambda s: str(s).translate(str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹'))
rd = lambda f: open(os.path.join(DIR, f), encoding='utf8').read()
plain = lambda s: re.sub(r'\s+', ' ', re.sub('<[^>]+>', '', s)).strip()
LOGO = '<svg class="sx-lo" viewBox="0 0 24 24" aria-hidden="true"><path d="M17.5 4.5H6l6 7.5-6 7.5h11.5"/><circle cx="17.6" cy="12" r="1.7" fill="currentColor" stroke="none"/></svg>'
QUIZ = 'خودت رو بسنج'
isquiz = lambda t: plain(t).startswith(QUIZ)  # گوارش عنوان بلندتری دارد: «خودت رو بسنج: سرنخ رو ببین، …»


def element(s, i):
    t, d = re.match(r'<(\w+)', s[i:])[1], 0
    for m in re.finditer(rf'<(/?){t}\b[^>]*>', s[i:]):
        d += -1 if m[1] else 1
        if not d: return s[i:i + m.end()]
    raise ValueError('تگ بسته نشده')


def art(i):
    o, d = motifs.M[i]; r = ''
    for k in range(24, 0, -1):
        w = k * 11; r += f'<g class="sx-rg" style="--k:{k};--p:{max(5, 58 - k * 3)}"><use href="#sx-mo" stroke-width="{w + 1.4:.1f}"/><use href="#sx-mo" stroke-width="{w}"/></g>'
    return f'<svg class="sx-art" viewBox="0 0 200 200" aria-hidden="true"><defs><g id="sx-mo">{o}</g></defs>{r}<g class="sx-o">{o}</g><g class="sx-d">{d}</g></svg>'


def author():
    """اسم روی جلد. چون مخزن عمومی است قفل‌دار در refs/author.bin نگه داشته می‌شود، نه در کد"""
    if not hasattr(author, 'v'):
        t = tempfile.mkdtemp(); f = os.path.join(os.path.dirname(HERE), 'refs', 'author.bin')
        if not os.path.exists(f):  # نسخهٔ موقتی که فقط بعضی پوشه‌ها را دارد
            b = subprocess.run(['git', 'show', 'HEAD:refs/author.bin'], cwd=HERE, capture_output=True, check=True).stdout; f = t + '/a.bin'; open(f, 'wb').write(b)
        subprocess.run([sys.executable, HERE + '/ref.py', 'open', f, t], check=True)
        author.v = open(t + '/name.txt', encoding='utf8').read().strip(); shutil.rmtree(t)
    return author.v


def head(label, title, intro, legend, extra=''):
    lg = ''.join(f'<span class="{ {"ok": "sx-gk", "no": "sx-gn", "nm": "sx-gm"}.get(c, "") }">{t}</span>' for c, t in legend)
    return (f'<header class="sx-h"><div class="sx-k ui">{LOGO}<span>فصل {label}</span></div><div class="sx-hh" role="heading" aria-level="1">{title}</div><div class="sx-hp">{intro}</div>' + (f'<div class="sx-lg ui">{lg}</div>' if lg else '') + extra + '</header>')


def raw(s, bid):
    """خروجی خام build.py یا sumcopy.py ← تکه‌های کتاب"""
    b0 = s.index('<body'); css = '\n'.join(re.findall(r'<style[^>]*>(.*?)</style>', s[:b0], re.S)); body = s[b0:]
    copy = 'k-main' in body; pre = 'k' if copy else 'ch'
    cls = ' '.join(c for c in (re.match(r'<body(?: class="([^"]*)")?', body)[1] or '').split() if c != 'k-in')
    a, b = body.index('<article'), body.rindex('</article>') + 10; arts = body[a:b]
    mcls = re.search(r'<main(?: class="([^"]*)")?[^>]*>', body)[1] or ''
    extra = re.sub(r'^.*?</main>', '', body[b:], flags=re.S); extra = extra[:extra.rindex('<script>')]
    cards = [(int(m[1]), m[2], m[3]) for m in re.finditer(r'<button type="button" class="k?-?cc" data-go="(\d+)"[^>]*><i>(.*?)</i><b>(.*?)</b>', body[:a])]
    home = body[:a]; sub = plain(re.search(r'<header class="(?:k-)?hero".*?<p>(.*?)</p>', home, re.S)[1]); src = plain(re.search(r'<header class="(?:k-)?hero"[^>]*><span[^>]*>(.*?)</span>', home, re.S)[1])
    q = re.search(r'نکتهٔ ([۰-۹]+) سؤال', sub); ch = []; out = []
    for n, l, t in cards:
        i = arts.index(f'id="{pre}{n}"'); i = arts.rindex('<article', 0, i); x = element(arts, i)
        nav = re.search(r'<nav[^>]*>.*?</nav>', x, re.S)[0]
        sec = [[m[1], m[2].strip()] for m in re.finditer(r'<a\b[^>]*href="#([^"]+)"[^>]*>(.*?)</a>', nav, re.S)]
        for d, _ in sec: assert f'id="{d}"' in x, (bid, n, d)
        h = element(x, re.search(r'<(?:header|div) class="(?:hero|sumhero|shero)"', x).start())
        intro = re.search(r'<p>(.*?)</p>', h, re.S); lg = re.search(r'<div class="legend">(.*?)</div>', h, re.S); mb = re.search(r'<div class="modebar">.*?</div>', h, re.S)
        legend = [(c.split()[-1], y) for c, y in re.findall(r'<span class="([^"]+)">(.*?)</span>', lg[1])] if lg else []
        x = x.replace(h, head(l, t, intro[1] if intro else '', legend, mb[0] if mb else ''), 1)
        ch.append(dict(n=n, l=l, t=t, s=sec)); out.append(x)
    return dict(id=bid, p=pre, css=css, cls=cls, mcls=re.sub(r'\s+', ' ', mcls.strip()), arts='\n'.join(out), extra=extra, ch=ch, sub=f'{fa(len({re.match("[۰-۹]+", c["l"])[0] for c in ch}))} فصل · ' + (f'نکتهٔ {q[1]} سؤال' if q else src))


def parts(s, bid):
    m = re.search(r'<script id="sx-src" type="application/json">(.*?)</script>', s, re.S)
    if not m: return raw(s, bid)
    d = json.loads(m[1]); d['css'] = re.search(r'<style id="sx-book">(.*?)</style>', s, re.S)[1]
    d['arts'] = re.search(r'<!--sx:arts-->(.*?)<!--/sx:arts-->', s, re.S)[1]; d['extra'] = re.search(r'<!--sx:extra-->(.*?)<!--/sx:extra-->', s, re.S)[1]
    return d


def dress(s, bid, title, color, quiz=None):
    """s: صفحهٔ خام یا قبلاً پوشیده‌شده. quiz: {شمارهٔ فصل: [{s,q,a,w}]}"""
    d = parts(s, bid); J = lambda x: json.dumps(x, ensure_ascii=False).replace('</', '<\\/'); ch = [dict(c, s=[list(x) for x in c['s']]) for c in d['ch']]; hide = ''; qs = ''
    for c in ch:
        q = (quiz or {}).get(c['n'])
        if not q: continue
        if isquiz(c['s'][-1][1]):  # نسخهٔ کوتاه قبلی پنهان می‌شود (پاک نمی‌شود)
            i = c['s'].pop()[0]; hide += f'#{i},.ss:has(>#{i}){{display:none!important}}'
        c['s'].append([f'sxq{c["n"]}', QUIZ]); qs += f'<script type="application/json" class="sx-qd" data-n="{c["n"]}">{J(q)}</script>'
    short = re.sub(r'^جمع[‌ ]?بندی\s+', '', title); ic = lambda p: f'<svg class="sx-i" viewBox="0 0 24 24" aria-hidden="true"><path d="{p}"/></svg>'
    x = '<svg class="sx-xx" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg>'
    fab = lambda c, t, p: f'<button type="button" class="sx-tb {c}" aria-label="{t}" aria-expanded="false">{ic(p)}{x}</button>'
    top = (f'<section class="sx sx-cover ui" aria-label="جلد">{art(bid)}<div class="sx-tx"><div class="sx-br">{LOGO}<span>جمع‌بندی</span></div><div class="sx-tt" role="heading" aria-level="1">{short}</div><p class="sx-au">{author()}</p><p class="sx-su">{d["sub"]}</p>'
           '<div class="sx-cb"><button type="button" class="sx-go" hidden></button><button type="button" class="sx-gt">فهرست' + ic('m6 9 6 6 6-6') + '</button></div></div></section>'
           '<section class="sx sx-ct ui" aria-label="فهرست کتاب"><div class="sx-cw"><div class="sx-cn" role="heading" aria-level="2">فهرست</div><div class="sx-cl"></div></div></section>')
    ui = ('<div class="sx sx-fb ui">' + fab('sx-tt1', 'فهرست', 'M9 6h11M9 12h11M9 18h11M4.5 6h.01M4.5 12h.01M4.5 18h.01') + '</div>'
          '<div class="sx sx-fb sx-fr ui">' + fab('sx-tt2', 'هایلایت‌ها', 'm9.5 11.5-4 4V19H9l4-4M9.5 11.5 16.6 4.4a1.4 1.4 0 0 1 2 0l1.5 1.5a1.4 1.4 0 0 1 0 2L13 15M9.5 11.5 13 15M13 20.5h7.5') + '<button type="button" class="sx-dt" hidden></button></div>'
          f'<div class="sx sx-sc ui"></div><aside class="sx sx-dr sx-dl ui" aria-label="فهرست"><div class="sx-dh"><button type="button" class="sx-hm" aria-label="رفتن به جلد">{LOGO}<span>{short}</span></button><button type="button" class="sx-ib sx-th"></button></div><div class="sx-pn"></div></aside>'
          '<aside class="sx sx-dr sx-dg ui" aria-label="هایلایت‌ها"><div class="sx-dh"><div class="sx-hm"><span>هایلایت‌ها</span><i></i></div></div><div class="sx-pn"></div></aside>'
          '<div class="sx sx-hb ui" hidden>' + ''.join(f'<button type="button" class="sxc-{c}" data-h="{c}" aria-label="{t}"></button>' for c, t in zip('ygpbs', ('زرد', 'سبز', 'صورتی', 'بنفش', 'آبی'))) + '<button type="button" class="sx-x" data-h="x">پاک</button></div><div class="sx sx-to ui" role="status" hidden></div>')
    keep = {k: d[k] for k in ('id', 'p', 'cls', 'mcls', 'ch', 'sub')}
    mc = ' '.join(x for x in (d['mcls'], 'sx-m') if x)
    return (f'<!DOCTYPE html>\n<html lang="fa" dir="rtl" data-theme="dark" style="--bc:{color}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>{title}</title><style id="sx-book">{d["css"]}</style><style id="sx-css">{rd("shell.css")}{hide}</style></head>'
            f'<body{f""" class="{d["cls"]}" """.rstrip() if d["cls"] else ""}>{top}<main class="{mc}" hidden><!--sx:arts-->{d["arts"]}<!--/sx:arts--></main>{ui}<!--sx:extra-->{d["extra"]}<!--/sx:extra-->{qs}'
            f'<script id="sx-src" type="application/json">{J(keep)}</script><script id="sx-data" type="application/json">{J(dict(id=bid, p=d["p"], t=title, ch=ch))}</script><script id="sx-js">{rd("shell.js")}</script></body></html>')


def main(a):
    import lock
    if a and a[0] in ('-h', '--help'): sys.exit(__doc__)
    if a and a[0] == '-w':
        i, o, bid, title, color = a[1:6]
        return open(o, 'w', encoding='utf8').write(dress(open(i, encoding='utf8').read(), bid, title, color, quizzes(bid)))
    out = None
    if a and a[0] == '-o': out, a = a[1], a[2:]
    d = lock.load(); _, cat = lock.hidden(d, os.environ['REF_PIN']); pub = lock.unb64(cat['s'])
    for m in [b for b in d['books'] if b['id'] in (a or motifs.M)]:
        q = quizzes(m['id']); old = lock.read_book(pub, m).decode(); new = dress(old, m['id'], m['title'], m['color'], q); assert dress(new, m['id'], m['title'], m['color'], q) == new, m['id']
        if out: open(os.path.join(out, m['id'] + '.html'), 'w', encoding='utf8').write(new); print(m['id'], len(new.encode()) // 1024, 'KB'); continue
        if new == old: print(m['id'], 'همان قبلی است'); continue
        m['v'] = m.get('v', 1) + 1; lock.write_book(pub, new.encode(), m); lock.save(d); print(m['id'], 'تازه شد')


def quizzes(bid):
    """سؤال‌های «خودت رو بسنج» که با tools/sumquiz.py ساخته شده‌اند (شاخهٔ quiz)"""
    import sumquiz
    return sumquiz.collect(bid)


if __name__ == '__main__': main(sys.argv[1:])
