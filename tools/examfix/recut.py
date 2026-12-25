#!/usr/bin/env python3
"""برش دوباره از روی خود فایل اسکن تایمکس (وقتی عکس‌های کتاب خراب‌اند و منبع در دست است). خروجی‌اش را swap.py جای عکس‌های قدیمی می‌گذارد.
  python3 tools/examfix/recut.py NAME file.pdf GUIDE_DIR
NAME یک اسم کوتاه لاتین برای این فایل است. برای این‌ها همین اسم را بده چون تنظیم مخصوص دارند یا امتحان شده‌اند: mamayi، zanan، eye، ortho، peds. GUIDE_DIR همان پوشه‌ای است که refs/exams/guide.bin در آن باز شده (اسکریپت‌های tx_*.py آن‌جاست).
مرحله‌ها (همان روش ثابت‌شدهٔ ۱۴ تایمکس ۱۴۰۵/۱۰/۱): ۱) صفحه‌ها با ۲۰۰ dpi خاکستری ۲) OCR هر صفحه با tesseract fas --psm 4 (TSV) ۳) tx_cut: عنوان آزمون، شروع سؤال، نشانهٔ «پاسخ صحیح است»
۴) برش هر تکه با tx_build.crop. کلید از این‌جا درنمی‌آید؛ swap.py کلیدهای خود کتاب را نگه می‌دارد.
حتماً نگاه کن: خط «q/exam» و «a/exam» باید برابر باشند و با تعداد سؤال سِت‌های کتاب بخوانند. اگر نخواند، OVR/ADD/DEL بالای tx_cut.py برای همین است (راهنما: GUIDE.md بخش ۶).
مسیرها در اسکریپت‌های tx_ ثابت است: /home/claude/work"""
import glob, os, pickle, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
W = '/home/claude/work'


def main(name, pdf, g):
    os.makedirs(f'{W}/scripts', exist_ok=True)
    for a, b in (('tx_lib.py', 'scripts/lib.py'), ('tx_cut.py', 'scripts/cut.py'), ('tx_build.py', 'scripts/build.py'), ('tx_tpl.png', 'tpl.png'), ('tx_tplh.png', 'tplh.png')): shutil.copy(os.path.join(g, a), f'{W}/{b}')
    pg, oc = f'{W}/pg/{name}', f'{W}/ocr/{name}'; os.makedirs(pg, exist_ok=True); os.makedirs(oc, exist_ok=True)
    if not glob.glob(pg + '/p-*.jpg'):
        subprocess.run(['pdftoppm', '-r', '200', '-gray', '-jpeg', pdf, pg + '/x'], check=True)
        for i, f in enumerate(sorted(glob.glob(pg + '/x-*.jpg'))): os.rename(f, f'{pg}/p-{i:03d}.jpg')
    P = sorted(glob.glob(pg + '/p-*.jpg')); print(name, len(P), 'صفحه', flush=True)

    def one(f):
        o = os.path.join(oc, os.path.basename(f)[:-4])
        if not os.path.exists(o + '.tsv'): subprocess.run(['tesseract', f, o, '-l', 'fas', '--psm', '4', 'tsv'], capture_output=True)
    with ThreadPoolExecutor(2) as ex: list(ex.map(one, P))
    r = subprocess.run([sys.executable, f'{W}/scripts/cut.py', name], capture_output=True, text=True); print(r.stdout[-3000:], r.stderr[-1500:])
    if r.returncode: sys.exit('tx_cut خطا داد')
    sys.path.insert(0, f'{W}/scripts'); sys.argv = ['build.py']; import build
    D = pickle.load(open(f'{W}/cut-{name}.pkl', 'rb')); out = []
    for eq, ea in zip(D['exams'], D['ans']):
        if name == 'peds' and len(ea['a']) == 17: eq = dict(eq, q=eq['q'][:13] + eq['q'][20:])      # پاسخ سؤال ۱۴ تا ۲۰ آزمون ۵ در خود PDF نیست؛ کتاب کتابخونه هم همین ۱۷ سؤال را دارد
        if len(eq['q']) != len(ea['a']): sys.exit(f'شمارش سؤال و پاسخ یک آزمون برابر نیست: {len(eq["q"])} و {len(ea["a"])}')
        out.append([dict(q=[x for x in (build.crop(name, *pp) for pp in q['parts']) if x], a=[x for x in (build.crop(name, *pp) for pp in a['parts']) if x], k=None) for q, a in zip(eq['q'], ea['a'])])
    f = f'{W}/built-{name}.pkl'; pickle.dump(out, open(f, 'wb'))
    print('آزمون‌ها:', [len(e) for e in out], '→', f); print('حالا: PIN=… PUB=… python3 tools/examfix/swap.py COURSE', f, 'FIRST_SET_ID --dry')


if __name__ == '__main__': main(*sys.argv[1:4]) if len(sys.argv) == 4 else print(__doc__)
