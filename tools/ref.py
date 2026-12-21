#!/usr/bin/env python3
"""فایل‌های کاری قفل‌دار (رفرنس و دستور کار)، جدا از کتاب‌های کتابخونه و بدون نمایش توی برنامه.
رمز از متغیر محیطی REF_PIN خونده می‌شه و توی مخزن نوشته نمی‌شه.
  REF_PIN=... python3 tools/ref.py pack DIR refs/x.bin
  REF_PIN=... python3 tools/ref.py open refs/x.bin DIR
"""
import hashlib, io, os, secrets, sys, zipfile
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
key = lambda salt: hashlib.pbkdf2_hmac('sha256', os.environ['REF_PIN'].encode(), salt, 600000, 32)
cmd, a, b = sys.argv[1:4]
if cmd == 'pack':
    m = io.BytesIO()
    with zipfile.ZipFile(m, 'w', zipfile.ZIP_DEFLATED) as z:
        for f in sorted(os.listdir(a)): z.write(os.path.join(a, f), f)
    s, iv = secrets.token_bytes(16), secrets.token_bytes(12)
    os.makedirs(os.path.dirname(b) or '.', exist_ok=True)
    open(b, 'wb').write(s + iv + AESGCM(key(s)).encrypt(iv, m.getvalue(), None))
elif cmd == 'open':
    d = open(a, 'rb').read()
    zipfile.ZipFile(io.BytesIO(AESGCM(key(d[:16])).decrypt(d[16:28], d[28:], None))).extractall(b)
