#!/usr/bin/env python3
"""نسخهٔ جدای «فقط آزمون‌ها» برای یه نفر دیگه (پوشهٔ exams/) با رمز مخصوص خودش.
  PUB='رمز عمومی' python3 tools/share.py sync        کتاب‌های قفسهٔ «آزمون‌ها» رو تازه می‌کنه (بعد از lock.py add خودش اجرا می‌شه)
  PUB='رمز عمومی' python3 tools/share.py newpin      رمز تازه می‌سازه و همه رو دوباره قفل می‌کنه (رمز قبلی از کار می‌افته)
  PUB='رمز عمومی' python3 tools/share.py pin         رمز فعلی رو نشون می‌ده
  PUB='رمز عمومی' python3 tools/share.py set-sync CODE   کدی که exams/setup.html می‌ده؛ همگام‌سازی خودکار رو روشن می‌کنه (توکن فقط به مخزن خصوصی exam-sync دسترسی داره)
رمز این نسخه با رمز عمومی قفل شده و توی refs/share.bin ئه.
exams/ کتاب جدا نداره: همون فایل‌های books/ رو می‌خونه و فقط کلیدشون این‌جا با رمز خودش قفل شده.
"""
import json, os, secrets, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lock

DIR = os.path.join(lock.ROOT, 'exams'); CAT = os.path.join(DIR, 'books.json'); PINF = os.path.join(lock.ROOT, 'refs', 'share.bin')
SHELF = 'آزمون‌ها'
ABC = 'abcdefghjkmnpqrstuvwxyz23456789'


def run(cmd, pub, code=None):
    d = lock.load(); ks = lock.ks(d, pub)
    if cmd == 'newpin':
        pin = '-'.join(''.join(secrets.choice(ABC) for _ in range(4)) for _ in range(3))
        cat, y = {'books': []}, None
        if os.path.exists(PINF) and os.path.exists(CAT):  # تنظیم همگام‌سازی با رمز تازه هم کار کنه
            ol = json.load(open(CAT, encoding='utf-8'))['lock']
            if 'y' in ol: y = lock.dec(lock.key(lock.dec(ks, open(PINF, 'rb').read()).decode(), ol['ss']), lock.unb64(ol['y']))
        open(PINF, 'wb').write(lock.enc(ks, pin.encode()))
    else:
        pin = lock.dec(ks, open(PINF, 'rb').read()).decode()
        if cmd == 'pin': return print(pin)
        cat = json.load(open(CAT, encoding='utf-8'))
    L = cat.setdefault('lock', {})
    if 'chk' not in L: L.update(iter=lock.ITER, ss=lock.b64(secrets.token_bytes(16)))
    k = lock.key(pin, L['ss'])
    if 'chk' in L: assert lock.dec(k, lock.unb64(L['chk'])) == lock.CHECK
    else: L['chk'] = lock.b64(lock.enc(k, lock.CHECK))
    if cmd == 'newpin' and y: L['y'] = lock.b64(lock.enc(k, y))
    if cmd == 'set-sync':
        c = json.loads(lock.dec(k, lock.unb64(code.strip()))); assert c['t'] and c['r'] and c['k']; L['y'] = code.strip(); print('همگام‌سازی روشن شد:', c['r'])
    old = {b['id']: b for b in cat['books']}; out = []
    for b in d['books']:
        if b['shelf'] != SHELF: continue
        if cmd == 'newpin': lock.write_book(ks, lock.read_book(ks, b), b); b['v'] = b.get('v', 1) + 1  # کلید کتاب هم عوض می‌شه تا رمز قبلی به درد نخوره
        ck = lock.dec(ks, lock.unb64(b['k'])); o = old.get(b['id'], {}); w = o.get('k')
        if not w or lock.dec(k, lock.unb64(w)) != ck: w = lock.b64(lock.enc(k, ck))
        out.append({**{x: b[x] for x in ('id', 'title', 'sub', 'shelf', 'color', 'icon', 'path', 'file')}, 'enc': 1, 'z': 1, 'v': b.get('v', 1), 'k': w})
    if cmd == 'newpin': lock.save(d)
    cat['books'] = out
    json.dump(cat, open(CAT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] not in (['sync'], ['newpin'], ['pin'], ['set-sync']) or len(a) != (2 if a[0] == 'set-sync' else 1): sys.exit(__doc__)
    run(a[0], os.environ['PUB'], *a[1:])
