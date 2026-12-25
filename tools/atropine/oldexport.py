#!/usr/bin/env python3
"""خروجی رمزِ نورولوژی برای «تست ارولوژی آتروپین» (کتاب قدیمی، uro-atropine):
python3 tools/atropine/oldexport.py uro-atropine.html neuro.html out.html   و بعد tools/neuro-model/longcopy.py
تابع‌هایی که هر نکته را به تیتر خودش وصل می‌کنند (خانهٔ جدول ← تیتر ستون/ردیف) عیناً از نورولوژیِ روز برداشته می‌شوند.
فقط هایلایت رمز؛ هایلایت معمولی، متن و کلیدهای ذخیره دست نمی‌خورند."""
import re, sys
S = open(sys.argv[1], encoding='utf8').read(); N = open(sys.argv[2], encoding='utf8').read()
def cut(s, a, b):
    assert s.count(a) == 1, (s.count(a), a)
    i = s.index(a); return s[i:s.index(b, i + 1)]
def swap(s, old, new):
    assert s.count(old) == 1, (s.count(old), old[:70]); return s.replace(old, new)
assert 'function cellPos(' not in S, 'قبلاً زده شده'
body = cut(N, "/* where a table cell stands:", 'var RZM=null;function rzm()')          # cellPos … rzSort, rzg
need = [cut(N, 'function clip(t,n){', '\n') + '\n', cut(N, 'var TG=null;', '/* caption · [group]'), cut(N, 'function piece(ms){', '\n') + '\n']
if 'function esc(' not in S: need.insert(0, re.search(r'function esc\(\w+\)\{.*?\}(?=\n|function)', N).group(0) + '\n')
S = swap(S, cut(S, 'function rzRows(){', 'var RZM=null;function rzm()'), ''.join(need) + body)
S = swap(S, cut(S, 'function exportRz(){', 'function renderHl('), cut(N, 'function exportRz(){', '/* ---- the normal-highlight list'))
S = swap(S, "$('#mkList').addEventListener('click',function(e){var ac=", cut(N, '/* one highlight dragged over several cells', "$('#mkList')") + "$('#mkList').addEventListener('click',function(e){var ac=")
S = swap(S, "var KS={};dr.ks.forEach(function(k){KS[k]=1});items=items.filter(function(it){return !KS[it.k]});save('hl',items);render();", 'rzCut(dr);')
S = swap(S, """var m=$('mark.hl[data-i="'+h.getAttribute('data-hl')+'"]');""", """var hk=h.getAttribute('data-hl'),m=hk.indexOf('~')>0?(rzRows().filter(function(r){return r.i===hk})[0]||{}).m0:$('mark.hl[data-i="'+hk+'"]');""")
S = swap(S, "RZM={};save('rzm',RZM);if(markMode", "RZM={};save('rzm',RZM);RZG={};save('rzg',RZG);if(markMode")
# «سایز < ۴ … سایز > ۴» تگ نیست؛ plain قبلی متن بین < و > را از خروجی می‌انداخت
S = swap(S, "function plain(s){return (s||'').replace(/<[^>]+>/g,'')", "function plain(s){return (s||'').replace(/<\\/?[a-z][^>]*>/gi,'')")
open(sys.argv[3], 'w', encoding='utf8').write(S); print('ok')
