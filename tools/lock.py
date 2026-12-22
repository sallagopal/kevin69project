#!/usr/bin/env python3
"""ابزار کتاب‌های قفل‌دار کتابخونه.

کلیدها از رمزها ساخته می‌شن (PBKDF2-SHA256) و هیچ رمز یا کلیدی توی مخزن نیست.
  python3 tools/lock.py add PUBLIC_PIN  in.html '{"id":..,"title":..,"sub":..,"shelf":..,"color":..,"icon":..}'
  python3 tools/lock.py add-hidden PRIVATE_PIN in.html '{...}'
  python3 tools/lock.py list-hidden PRIVATE_PIN
  python3 tools/lock.py remove-hidden PRIVATE_PIN ID
  python3 tools/lock.py decrypt PIN books/x.bin out.html
  python3 tools/lock.py set-sync CODE              (کدی که دکمهٔ «همگام‌سازی» توی برنامه می‌ده)
  python3 tools/lock.py repin OLD_PRIVATE_PIN NEW_PRIVATE_PIN
برای نسخهٔ جدیدِ یه کتابِ موجود، همون add / add-hidden رو با همون id بزن؛ عدد v خودش بالا می‌ره.
"""
import base64, hashlib, json, os, re, secrets, sys
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAT = os.path.join(ROOT, 'books.json')
ITER = 600000
CHECK = b'kevin69-ok'
b64 = lambda b: base64.b64encode(b).decode()
unb64 = base64.b64decode


def key(pin, salt):
    return hashlib.pbkdf2_hmac('sha256', pin.encode(), unb64(salt), ITER, 32)


def enc(k, data):
    iv = secrets.token_bytes(12)
    return iv + AESGCM(k).encrypt(iv, data, None)


def dec(k, blob):
    return AESGCM(k).decrypt(blob[:12], blob[12:], None)


def load():
    return json.load(open(CAT, encoding='utf-8'))


def save(d):
    json.dump(d, open(CAT, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    open(CAT, 'a').write('\n')


def lockinfo(d):
    L = d.setdefault('lock', {})
    L.setdefault('iter', ITER)
    L.setdefault('ss', b64(secrets.token_bytes(16)))
    L.setdefault('sp', b64(secrets.token_bytes(16)))
    return L


def ks(d, pin):
    L = lockinfo(d)
    k = key(pin, L['ss'])
    if 'chk' in L:
        try:
            assert dec(k, unb64(L['chk'])) == CHECK
        except Exception:
            sys.exit('رمز عمومی اشتباهه')
    else:
        L['chk'] = b64(enc(k, CHECK))
    return k


def hidden(d, pin):
    L = lockinfo(d)
    k = key(pin, L['sp'])
    if 'x' in L:
        try:
            return k, json.loads(dec(k, unb64(L['x'])))
        except Exception:
            sys.exit('رمز شخصی اشتباهه')
    return k, {'books': []}


def put_hidden(d, k, cat):
    lockinfo(d)['x'] = b64(enc(k, json.dumps(cat, ensure_ascii=False).encode()))


def prepare(path, name):
    """مسیرِ اصلیِ کتاب رو به صفحه می‌ده تا هایلایت‌هایی که به آدرس صفحه بسته‌ان گم نشن."""
    s = open(path, encoding='utf-8').read()
    s = s.replace("'hl-v1:'+location.pathname", "'hl-v1:'+(window.__BOOKPATH||location.pathname)")
    return s.encode()


def write_bin(k, data, fname):
    os.makedirs(os.path.join(ROOT, 'books'), exist_ok=True)
    open(os.path.join(ROOT, 'books', fname), 'wb').write(enc(k, data))


def upsert(lst, meta):
    old = next((b for b in lst if b['id'] == meta['id']), None)
    if old:
        meta.setdefault('file', old['file'])
        meta['v'] = old.get('v', 1) + 1
        lst[lst.index(old)] = {**old, **meta}
    else:
        lst.append(meta)


def main(a):
    d = load()
    cmd = a[0]
    if cmd == 'add':
        pin, src, meta = a[1], a[2], json.loads(a[3])
        k = ks(d, pin)
        meta.setdefault('path', os.path.basename(src))
        meta['enc'] = 1
        meta.setdefault('file', meta['id'] + '.bin')
        upsert(d['books'], meta)
        m = next(b for b in d['books'] if b['id'] == meta['id'])
        write_bin(k, prepare(src, m['path']), m['file'])
    elif cmd == 'add-hidden':
        pin, src, meta = a[1], a[2], json.loads(a[3])
        k, cat = hidden(d, pin)
        meta.setdefault('path', os.path.basename(src))
        meta['enc'] = 2
        meta.setdefault('file', 'h-' + secrets.token_hex(6) + '.bin')
        upsert(cat['books'], meta)
        m = next(b for b in cat['books'] if b['id'] == meta['id'])
        write_bin(k, prepare(src, m['path']), m['file'])
        put_hidden(d, k, cat)
    elif cmd == 'link':  # کلید عمومی رو داخل فهرست مخفی می‌ذاره تا رمز شخصی همه‌چی رو باز کنه
        kpub = ks(d, a[1])
        k, cat = hidden(d, a[2])
        cat['s'] = b64(kpub)
        put_hidden(d, k, cat)
    elif cmd == 'list-hidden':
        print(json.dumps(hidden(d, a[1])[1].get('books'), ensure_ascii=False, indent=1))
        return
    elif cmd == 'remove-hidden':
        k, cat = hidden(d, a[1])
        b = next(b for b in cat['books'] if b['id'] == a[2])
        cat['books'].remove(b)
        os.remove(os.path.join(ROOT, 'books', b['file']))
        put_hidden(d, k, cat)
    elif cmd == 'set-sync':  # تنظیمات همگام‌سازی، از قبل با رمز شخصی توی برنامه رمزنگاری شده
        code = a[1].strip()
        assert len(unb64(code)) > 28
        lockinfo(d)['y'] = code
    elif cmd == 'repin':  # عوض کردن رمز شخصی: کتاب‌های مخفی، فهرست مخفی و تنظیمات همگام‌سازی
        L = lockinfo(d)
        k_old, cat = hidden(d, a[1])
        new = a[2]
        L['sp'] = b64(secrets.token_bytes(16))
        k_new = key(new, L['sp'])
        for b in cat['books']:
            f = os.path.join(ROOT, 'books', b['file'])
            data = dec(k_old, open(f, 'rb').read())
            open(f, 'wb').write(enc(k_new, data))
        if 'y' in L:
            L['y'] = b64(enc(k_new, dec(k_old, unb64(L['y']))))
        put_hidden(d, k_new, cat)
        print('رمز شخصی عوض شد؛', len(cat['books']), 'کتاب مخفی دوباره قفل شد')
    elif cmd == 'decrypt':
        L = lockinfo(d)
        blob = open(a[2], 'rb').read()
        for salt in (L['ss'], L['sp']):
            try:
                open(a[3], 'wb').write(dec(key(a[1], salt), blob))
                return
            except Exception:
                pass
        sys.exit('باز نشد')
    else:
        sys.exit(__doc__)
    save(d)
    if cmd == 'add' and meta.get('shelf') == 'آزمون‌ها' and os.path.exists(os.path.join(ROOT, 'refs', 'share.bin')):
        sys.modules['lock'] = sys.modules[__name__]
        import share  # نسخهٔ جدای آزمون‌ها (exams/) هم تازه می‌شه
        share.run('sync', a[1])


if __name__ == '__main__':
    main(sys.argv[1:]) if len(sys.argv) > 1 else print(__doc__)
