#!/usr/bin/env python3
"""نسخهٔ جدای «فقط آزمون‌ها» (پوشهٔ exams/): هر نفر رمز، اسم، همگام‌سازی و سقف دستگاه خودش رو داره.
  PUB='رمز عمومی' python3 tools/share.py sync                 کتاب‌های قفسهٔ «آزمون‌ها» رو تازه می‌کنه (بعد از lock.py add خودش اجرا می‌شه)
  PUB=… PIN='رمز شخصی' python3 tools/share.py list            آدم‌ها و رمزهاشون
  PUB=… PIN=… python3 tools/share.py add NAME [LIMIT]         آدم جدید؛ رمزش رو چاپ می‌کنه (LIMIT سقف دستگاه، پیش‌فرض ۳)
  PUB=… PIN=… python3 tools/share.py remove NAME              دسترسی رو می‌بنده (بقیه چیزی دانلود نمی‌کنن و رمزشون عوض نمی‌شه)
  PUB=… PIN=… python3 tools/share.py reset NAME               دستگاه‌های ثبت‌شده‌ش صفر می‌شن (گوشی عوض کرده)
  PUB=… PIN=… python3 tools/share.py give NAME BOOK_ID        یه کتاب دیگهٔ کتابخونه رو فقط برای همین نفر می‌ذاره (take پسش می‌گیره)
exams/ کتاب جدا نداره: همون فایل‌های books/ رو می‌خونه. کلید کتاب‌ها این‌جا با کلید مشترک M قفله و M برای هر نفر با رمز خودش (lock.u).
کتاب‌های give کلید جدا دارن (X) که فقط توی بستهٔ همون آدم‌هاست.
refs/share.bin کلیدهای M و X با رمز عمومی • refs/share-users.bin آدم‌ها و توکن همگام‌سازی با رمز شخصی (توکن فقط به مخزن خصوصی exam-sync دسترسی داره).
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
    d = lock.load(); ks = lock.ks(d, pub); cat = json.load(open(CAT, encoding='utf-8')); L = cat['lock']; G = lock.dec(ks, rd(MF)); G = json.loads(G) if G[:1] == b'{' else {'m': lock.b64(G), 'x': {}}; M, X = lock.unb64(G['m']), G['x']
    if cmd != 'sync':
        kp = lock.hidden(d, os.environ['PIN'])[0]; A = json.loads(lock.dec(kp, rd(UF))); U = A['users']
        if cmd == 'list':
            for u in U: print(u['name'], u['pin'], 'سقف', u['lim'], *u.get('x', []))
            return
        u = next((x for x in U if x['name'] == a[0]), None)
        if (u is None) != (cmd == 'add'): sys.exit('این اسم هست' if u else 'این اسم نیست')
        if cmd == 'add':
            i = secrets.token_hex(4); u = dict(name=a[0], pin='-'.join(''.join(secrets.choice(ABC) for _ in range(4)) for _ in range(3)), lim=int(a[1]) if len(a) > 1 else 3, ep=1,
                                               k=lock.b64(secrets.token_bytes(32)), f=f'sync-{i}.bin', dv=f'dev-{i}.bin'); U.append(u); print(u['name'], u['pin'])
        elif cmd == 'reset': u['ep'] += 1
        elif cmd == 'remove': U.remove(u); M = secrets.token_bytes(32); [X.update({i: lock.b64(secrets.token_bytes(32))}) for i in u.get('x', [])]
        elif cmd == 'give':
            if not any(b['id'] == a[1] and b['shelf'] != SHELF for b in d['books']): sys.exit('این کتاب توی قفسه‌های عمومی نیست')
            u['x'] = sorted({*u.get('x', []), a[1]}); X.setdefault(a[1], lock.b64(secrets.token_bytes(32)))
        elif cmd == 'take': u['x'] = [i for i in u.get('x', []) if i != a[1]]; X[a[1]] = lock.b64(secrets.token_bytes(32))
        used = {i for v in U for i in v.get('x', [])}; X = {i: v for i, v in X.items() if i in used}
        wr(MF, lock.enc(ks, json.dumps({'m': lock.b64(M), 'x': X}).encode()))
        wr(UF, lock.enc(kp, json.dumps(A, ensure_ascii=False).encode()))
        L['u'] = [lock.b64(lock.enc(lock.key(u['pin'], L['ss']), json.dumps({'m': lock.b64(M), 't': A['t'], 'r': A['r'], 'x': {i: X[i] for i in u.get('x', [])}, **{x: u[x] for x in ('name', 'lim', 'ep', 'k', 'f', 'dv')}}, ensure_ascii=False).encode())) for u in U]
    old = {b['id']: b for b in cat['books']}; out = []
    for b in d['books']:
        x = b['id'] in X
        if b['shelf'] != SHELF and not x: continue
        W = lock.unb64(X[b['id']]) if x else M
        ck = lock.dec(ks, lock.unb64(b['k'])); w = old.get(b['id'], {}).get('k')
        try: assert lock.dec(W, lock.unb64(w)) == ck
        except Exception: w = lock.b64(lock.enc(W, ck))
        out.append({**{x: b[x] for x in ('id', 'title', 'sub', 'shelf', 'color', 'icon', 'path', 'file')}, 'enc': 1, 'z': 1, 'v': b.get('v', 1), 'k': w, **({'x': 1} if x else {})})
    cat['books'] = out
    with open(CAT, 'w', encoding='utf-8') as o: json.dump(cat, o, ensure_ascii=False, indent=1)


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] not in ('sync', 'list', 'add', 'remove', 'reset', 'give', 'take') or len(a) not in {'sync': (1,), 'list': (1,), 'add': (2, 3), 'give': (3,), 'take': (3,)}.get(a[0], (2,)): sys.exit(__doc__)
    run(a[0], os.environ['PUB'], *a[1:])
