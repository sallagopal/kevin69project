#!/usr/bin/env python3
"""نسخهٔ جدای «فقط آزمون‌ها» (پوشهٔ exams/): هر نفر رمز، اسم، همگام‌سازی و سقف دستگاه خودش رو داره.
  PUB='رمز عمومی' python3 tools/share.py sync                 کتاب‌های قفسهٔ «آزمون‌ها» رو تازه می‌کنه (بعد از lock.py add خودش اجرا می‌شه)
  PUB=… PIN='رمز شخصی' python3 tools/share.py list            آدم‌ها و رمزهاشون
  PUB=… PIN=… python3 tools/share.py add NAME [LIMIT]         آدم جدید؛ رمزش رو چاپ می‌کنه (LIMIT سقف دستگاه، پیش‌فرض ۳)
  PUB=… PIN=… python3 tools/share.py remove NAME              دسترسی رو می‌بنده (بقیه چیزی دانلود نمی‌کنن و رمزشون عوض نمی‌شه)
  PUB=… PIN=… python3 tools/share.py reset NAME               دستگاه‌های ثبت‌شده‌ش صفر می‌شن (گوشی عوض کرده)
exams/ کتاب جدا نداره: همون فایل‌های books/ رو می‌خونه. کلید کتاب‌ها این‌جا با کلید مشترک M قفله و M برای هر نفر با رمز خودش (lock.u).
refs/share.bin کلید M با رمز عمومی • refs/share-users.bin آدم‌ها و توکن همگام‌سازی با رمز شخصی (توکن فقط به مخزن خصوصی exam-sync دسترسی داره).
"""
import json, os, secrets, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lock

CAT = os.path.join(lock.ROOT, 'exams', 'books.json'); MF = os.path.join(lock.ROOT, 'refs', 'share.bin'); UF = os.path.join(lock.ROOT, 'refs', 'share-users.bin')
SHELF = 'آزمون‌ها'
ABC = 'abcdefghjkmnpqrstuvwxyz23456789'
rd = lambda f: open(f, 'rb').read()


def wr(f, b):
    with open(f, 'wb') as o: o.write(b)


def run(cmd, pub, *a):
    d = lock.load(); ks = lock.ks(d, pub); cat = json.load(open(CAT, encoding='utf-8')); L = cat['lock']; M = lock.dec(ks, rd(MF))
    if cmd != 'sync':
        kp = lock.hidden(d, os.environ['PIN'])[0]; A = json.loads(lock.dec(kp, rd(UF))); U = A['users']
        if cmd == 'list':
            for u in U: print(u['name'], u['pin'], 'سقف', u['lim'])
            return
        u = next((x for x in U if x['name'] == a[0]), None)
        if (u is None) != (cmd == 'add'): sys.exit('این اسم هست' if u else 'این اسم نیست')
        if cmd == 'add':
            i = secrets.token_hex(4); u = dict(name=a[0], pin='-'.join(''.join(secrets.choice(ABC) for _ in range(4)) for _ in range(3)), lim=int(a[1]) if len(a) > 1 else 3, ep=1,
                                               k=lock.b64(secrets.token_bytes(32)), f=f'sync-{i}.bin', dv=f'dev-{i}.bin'); U.append(u); print(u['name'], u['pin'])
        elif cmd == 'reset': u['ep'] += 1
        elif cmd == 'remove': U.remove(u); M = secrets.token_bytes(32); wr(MF, lock.enc(ks, M))
        wr(UF, lock.enc(kp, json.dumps(A, ensure_ascii=False).encode()))
        L['u'] = [lock.b64(lock.enc(lock.key(u['pin'], L['ss']), json.dumps({'m': lock.b64(M), 't': A['t'], 'r': A['r'], **{x: u[x] for x in ('name', 'lim', 'ep', 'k', 'f', 'dv')}}, ensure_ascii=False).encode())) for u in U]
    old = {b['id']: b for b in cat['books']}; out = []
    for b in d['books']:
        if b['shelf'] != SHELF: continue
        ck = lock.dec(ks, lock.unb64(b['k'])); w = old.get(b['id'], {}).get('k')
        try: assert lock.dec(M, lock.unb64(w)) == ck
        except Exception: w = lock.b64(lock.enc(M, ck))
        out.append({**{x: b[x] for x in ('id', 'title', 'sub', 'shelf', 'color', 'icon', 'path', 'file')}, 'enc': 1, 'z': 1, 'v': b.get('v', 1), 'k': w})
    cat['books'] = out
    with open(CAT, 'w', encoding='utf-8') as o: json.dump(cat, o, ensure_ascii=False, indent=1)


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] not in ('sync', 'list', 'add', 'remove', 'reset') or (a[0] in ('add', 'remove', 'reset')) != (len(a) > 1): sys.exit(__doc__)
    run(a[0], os.environ['PUB'], *a[1:])
