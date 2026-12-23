#!/usr/bin/env python3
"""انتخاب‌های Salla برای صف ENT (متنی که از صفحهٔ «الک رمزهای ENT» کپی می‌کند) را آماده می‌کند. خودش چیزی را ثبت نمی‌کند.
  REF_PIN=… python3 tools/review/ent_apply.py RESULT.txt OUT
OUT/guide     برای  ramz.py guide ent OUT/guide   (یادداشت ادغام‌ها و باریوم؛ شناسه‌ها هنوز همان‌اند)
OUT/low.json  برای  ramz.py low ent OUT/low.json  (بعد از guide؛ حذف‌ها و ادغام‌ها از صف بیرون می‌روند و شناسه‌ها از نو چیده می‌شوند)
OUT/add.md    نکته‌های اضافه‌شده‌ای که او انتخاب کرده، برای نوشتن مبحث تازه
فقط وقتی کار می‌کند که مبحث‌های ۱ تا ۳۸ هنوز همان ۱۹۱ خونه را داشته باشند، تا دو بار اجرا نشود. مبحث‌های تازه (۳۹ به بعد) دست نمی‌خورند.
بعد از ramz.py add دوباره اجرا شود تا guide از تازه‌ترین صف ساخته شود."""
import json, os, re, subprocess, sys, tempfile
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); src, out = sys.argv[1:3]
sh = lambda *a: subprocess.run(a, cwd=R, check=True, capture_output=True).stdout
def unlock(p): d = tempfile.mkdtemp(); sh(sys.executable, 'tools/ref.py', 'open', p, d); return d
sh('git', 'fetch', '-q', '--depth=1', 'origin', 'ramz'); b = tempfile.mkdtemp() + '/g.bin'; open(b, 'wb').write(sh('git', 'show', 'FETCH_HEAD:b/ent/guide.bin')); g = unlock(b)
Q = json.load(open(g + '/queue.json', encoding='utf8')); I = json.load(open(unlock('refs/ent-review.bin') + '/items.json', encoding='utf8'))
S = {s['id']: (t, s) for t in Q['topics'] for s in t['slots']}
old = sum(len(q['slots']) for q in Q['topics'] if int(q['n']) <= 38)
if old != 191: sys.exit(f'مبحث‌های ۱ تا ۳۸ صف ENT الان {old} خونه دارند، نه ۱۹۱؛ پس انتخاب‌ها قبلاً اجرا شده‌اند یا صف عوض شده. اول ramz.py status ent را ببین.')
t = open(src, encoding='utf8').read()
def part(h):
    m = re.search(rf'^\s*{h}[^:\n]*\(([۰-۹]+)\):[ \t]*(.*)$', t, re.M)
    if not m: sys.exit(f'بخش «{h}» در متن نیست؛ شاید کامل کپی نشده')
    L = [] if 'هیچ‌کدوم' in m[2] else [x.strip() for x in m[2].split('،') if x.strip()]; n = int(m[1].translate(str.maketrans('۰۱۲۳۴۵۶۷۸۹', '0123456789')))
    if len(L) != n: sys.exit(f'بخش «{h}» {n} شناسه گفته ولی {len(L)} تا دارد؛ متن ناقص است')
    return L
dele, fold, back, add = part('حذف'), part('ادغام'), part('از حذف یا ادغام برگرده'), part('اضافه'); A = {x['id']: x for x in I['add']}; F = {x['id']: x['into'] for x in I['fold']}
bad = [x for x in dele + fold + back if x not in S] + [x for x in fold if x not in F] + [x for x in add if x not in A]
if bad or set(dele) & set(fold): sys.exit('شناسهٔ ناشناخته یا تکراری: ' + '، '.join(bad or sorted(set(dele) & set(fold))))
# متن‌هایی که خودش روی صفحه ویرایش کرده، عیناً جای متن اول می‌نشینند
ed = re.findall(r'^\s*[-•]\s*(\S+(?: \S+)?) \(ویرایش خودم\):[ \t]*(.+?)\s*$', t, re.M); m = re.search(r'متن‌هایی که خودم ویرایش کردم \(([۰-۹]+)\)', t); n = int(m[1].translate(str.maketrans('۰۱۲۳۴۵۶۷۸۹', '0123456789'))) if m else 0
if len(ed) != n: sys.exit(f'بخش ویرایش‌ها {n} مورد گفته ولی {len(ed)} تا خوانده شد؛ متن ناقص است')
for x, tx in ed:
    if x in S: S[x][1]['text'] = tx
    elif x in A: A[x]['t'] = tx; A[x]['p'] += ' | ویرایش خودم: همین متن مبناست'
    else: sys.exit('شناسهٔ ناشناخته در ویرایش‌ها: ' + x)
if [x for x, _ in ed if x in S]: print('متن این خونه‌ها را خودش عوض کرده؛ اگر سؤالشان (q) با متن تازه نمی‌خواند، در OUT/guide/queue.json درستش کن: ' + '، '.join(x for x, _ in ed if x in S))
move = list(dele)
for x in fold:
    to = F[x]; tx = S[x][1]['text']
    if to in S and to not in dele and to not in fold: S[to][0].setdefault('notes', []).append(f'ادغام (انتخاب Salla): این نکته رمز جدا ندارد و کنار یا در کلیدِ خونهٔ {to} می‌آید: {tx}'); move.append(x)
    elif to == 'اضافه' and I['hitz'] in add: S[x][0].setdefault('notes', []).append('ادغام (انتخاب Salla): این نکته رمز جدا ندارد و در مبحث تازهٔ نشانهٔ Hitzelberger می‌آید: ' + tx); move.append(x)
    else: print(f'توجه: {x} قرار بود ادغام شود ولی مقصدش ({to}) انتخاب نشده یا حذف شده؛ {x} خونهٔ جدا ماند')
m = re.search(r'باریوم سوالو[^:\n]*:\s*(.+)', t); ch = m[1] if m else sys.exit('جواب باریوم در متن نیست')
s = S['۲۶ ج'][1]; T26 = S['۲۶ ج'][0]
if 'هر دو' in ch: s['q'], s['text'] = 'بعد از سوختگی شیمیایی مری، کیوبی ENT و لارنس هر کدوم کی باریوم سوالو می‌گیرن؟', 'طبق کیوبی ENT هفتهٔ ۳ تا ۴ و طبق لارنس ۴ تا ۶ هفته بعد باریوم سوالو گرفته می‌شه.'
elif '۳ تا ۴' in ch: s['q'], s['text'] = 'طبق کیوبی ENT، بعد از سوختگی شیمیایی مری کی باریوم سوالو می‌گیریم؟', 'هفتهٔ ۳ تا ۴ بعد از بلع، برای بررسی تنگی باریوم سوالو گرفته می‌شه.'
T26.setdefault('notes', []).append('انتخاب Salla برای زمان باریوم سوالو (۲۰۲۶/۱۲/۲۳): ' + ch.strip().rstrip('.') + '. اگر یادداشت دیگری با این نخواند، همین درست است.')
os.makedirs(out + '/guide', exist_ok=True); W = lambda p, x: open(f'{out}/{p}', 'w', encoding='utf8').write(x)
for f in ('GUIDE.md', 'hooks.json'): W('guide/' + f, open(f'{g}/{f}', encoding='utf8').read())
W('guide/queue.json', json.dumps(Q, ensure_ascii=False, indent=1)); W('low.json', json.dumps(move, ensure_ascii=False)); W('add.md', '\n'.join(f"- {x} | {A[x]['g']} | {A[x]['t']} | {A[x]['p']}" for x in add) + '\n')
print(f'حذف {len(dele)}، ادغام {len(move) - len(dele)}، برگشته {len(back)}، اضافه {len(add)}؛ خونه‌های مانده باید {len(S) - len(move)} باشد')
