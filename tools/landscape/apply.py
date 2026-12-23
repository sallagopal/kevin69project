#!/usr/bin/env python3
"""حالت افقی/دو ستونه را روی یک کتاب HTML کتابخونه سوار می‌کند (راهنما: GUIDE.md).
  python3 tools/landscape/apply.py in.html out.html
دوباره زدنش روی خروجی قبلی بی‌خطر است: بلوک‌های قبلی را برمی‌دارد و نسخهٔ تازه را می‌گذارد."""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
src, dst = sys.argv[1:3]
css = open(os.path.join(HERE, 'col.css'), encoding='utf8').read()
js = open(os.path.join(HERE, 'col.js'), encoding='utf8').read()
assert '</script>' not in js
s = open(src, encoding='utf8').read()
s = re.sub(r'<style id="colFix">.*?</style>\n', '', s, flags=re.S)
s = re.sub(r'<script id="colFixJs">.*?</script>\n', '', s, flags=re.S)
# حالت «تمرکز» کتاب نباید خط جداکنندهٔ ردیف‌ها را یک «واحد متن» حساب کند
a = ':not(.tw-pair):not(.ckp)'
if a in s and a + ':not(.cbk)' not in s:
    s = s.replace(a, a + ':not(.cbk)')
i = s.rfind('</body>')
assert i > 0, 'no </body>'
s = s[:i] + '<style id="colFix">\n' + css + '</style>\n<script id="colFixJs">' + js + '</script>\n' + s[i:]
open(dst, 'w', encoding='utf8').write(s)
print('ok', len(s))
