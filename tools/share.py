#!/usr/bin/env python3
"""نسخهٔ جدای «فقط آزمون‌ها» برای یه نفر دیگه (پوشهٔ exams/) با رمز مخصوص خودش.
  PUB='رمز عمومی' python3 tools/share.py sync        کتاب‌های قفسهٔ «آزمون‌ها» رو تازه می‌کنه (بعد از lock.py add خودش اجرا می‌شه)
  PUB='رمز عمومی' python3 tools/share.py newpin      رمز تازه می‌سازه و همه رو دوباره قفل می‌کنه (رمز قبلی از کار می‌افته)
  PUB='رمز عمومی' python3 tools/share.py pin         رمز فعلی رو نشون می‌ده
رمز این نسخه با رمز عمومی قفل شده و توی refs/share.bin ئه. کتاب‌ها قبل از قفل شدن gzip می‌شن (z:1) تا جا کم بگیرن.
"""
import gzip, json, os, secrets, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lock

DIR = os.path.join(lock.ROOT, 'exams'); CAT = os.path.join(DIR, 'books.json'); PINF = os.path.join(lock.ROOT, 'refs', 'share.bin')
SHELF = 'آزمون‌ها'
ABC = 'abcdefghjkmnpqrstuvwxyz23456789'


def run(cmd, pub):
    d = lock.load(); ks = lock.ks(d, pub)
    if cmd == 'newpin':
        pin = '-'.join(''.join(secrets.choice(ABC) for _ in range(4)) for _ in range(3))
        open(PINF, 'wb').write(lock.enc(ks, pin.encode()))
        cat = {'books': []}
    else:
        pin = lock.dec(ks, open(PINF, 'rb').read()).decode()
        if cmd == 'pin': return print(pin)
        cat = json.load(open(CAT, encoding='utf-8'))
    L = cat.setdefault('lock', {})
    if 'chk' not in L: L.update(iter=lock.ITER, ss=lock.b64(secrets.token_bytes(16)))
    k = lock.key(pin, L['ss'])
    if 'chk' in L: assert lock.dec(k, lock.unb64(L['chk'])) == lock.CHECK
    else: L['chk'] = lock.b64(lock.enc(k, lock.CHECK))
    old = {b['id']: b for b in cat['books']}; out = []; os.makedirs(os.path.join(DIR, 'books'), exist_ok=True)
    for b in d['books']:
        if b['shelf'] != SHELF: continue
        o = old.get(b['id']); m = {x: b[x] for x in ('id', 'title', 'sub', 'shelf', 'color', 'icon', 'path')}
        m.update(enc=1, z=1, src=b.get('v', 1), file=o['file'] if o else secrets.token_hex(6) + '.bin', v=o['v'] if o else 1)
        f = os.path.join(DIR, 'books', m['file'])
        if not o or o['src'] != m['src'] or not os.path.exists(f):
            if o: m['v'] += 1
            html = lock.dec(ks, open(os.path.join(lock.ROOT, 'books', b['file']), 'rb').read())
            open(f, 'wb').write(lock.enc(k, gzip.compress(html, 9))); print('exams/', b['id'])
        out.append(m)
    cat['books'] = out; keep = {b['file'] for b in out}
    for f in os.listdir(os.path.join(DIR, 'books')):
        if f not in keep: os.remove(os.path.join(DIR, 'books', f))
    json.dump(cat, open(CAT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    if len(sys.argv) != 2 or sys.argv[1] not in ('sync', 'newpin', 'pin'): sys.exit(__doc__)
    run(sys.argv[1], os.environ['PUB'])
