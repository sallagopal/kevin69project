#!/usr/bin/env python3
"""تم آتش را از یک کتاب برمی‌دارد (سالا این تم را در هیچ کتابی نمی‌خواهد؛ فقط روز و شب).   nofire.py in.html out.html
هر کس روی آتش بوده، شب را می‌بیند. ظاهر روز و شب عوض نمی‌شود."""
import re, sys
F = '[data-theme="fire"]'; D = 'html[data-theme="dark"]'
def split(sel):
    out, d, p = [], 0, 0
    for i, c in enumerate(sel):
        if c in '([': d += 1
        elif c in ')]': d -= 1
        elif c == ',' and not d: out.append(sel[p:i]); p = i + 1
    return out + [sel[p:]]
def css(s):
    if F not in s and 'flame' not in s: return s
    s = s.replace(':is(' + D + ',html' + F + ')', D).replace(':not(' + F + ')', '[data-theme]')   # همان وزن قبلی، تا ترتیب قانون‌ها به هم نخورد
    s = re.sub(r'/\* =+ تم آتش.*?\*/\n?', '', s).replace('، هایلایت و تم آتش دست‌نخورده', ' و هایلایت دست‌نخورده')
    out, p = [], 0
    for m in re.finditer(r'/\*.*?\*/|([^{}/]|/(?!\*))+\{[^{}]*\}\n?', s, re.S):
        t = m.group(0)
        if t.startswith('/*') or (F not in t and 'flame' not in t): continue
        h, b = t.split('{', 1); lead = h[:len(h) - len(h.lstrip())]
        keep = [x for x in split(h.strip()) if F not in x and 'flame' not in x]
        out.append(s[p:m.start()]); p = m.end()
        out.append(lead + ','.join(keep) + '{' + b if keep else lead)
    return ''.join(out) + s[p:]
def apply(s):
    s = re.sub(r'(<style[^>]*>)(.*?)(</style>)', lambda m: m.group(1) + css(m.group(2)) + m.group(3), s, flags=re.S)
    s = re.sub(r'<svg class="flame".*?</svg>', '', s, flags=re.S)
    def rep(a, b):
        nonlocal s
        assert s.count(a) == 1, (a, s.count(a)); s = s.replace(a, b)
    rep('title="تم: روز / شب / آتش" aria-label="تغییر تم: روز، شب، آتش"', 'title="تم: روز / شب" aria-label="تغییر تم: روز، شب"')
    rep("var THEMES=['light','dark','fire'],TNAME={light:'روز',dark:'شب',fire:'آتش'};", "var THEMES=['light','dark'],TNAME={light:'روز',dark:'شب'};")
    rep("S.theme=THEMES[(i+1)%3]", "S.theme=THEMES[(i+1)%2]")
    rep("theme:load('theme',null)", "theme:load('theme',null)==='light'?'light':load('theme',null)?'dark':null")   # آتشِ ذخیره‌شده = شب
    assert F not in s and 'flame' not in s
    return s
if __name__ == '__main__':
    s = apply(open(sys.argv[1], encoding='utf8').read()); open(sys.argv[2], 'w', encoding='utf8').write(s); print('ok', len(s))
