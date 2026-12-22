#!/usr/bin/env python3
"""فایل‌های کاری قفل‌دار (رفرنس و دستور کار)، جدا از کتاب‌های کتابخونه و بدون نمایش توی برنامه.
رمز از متغیر محیطی REF_PIN خونده می‌شه و توی مخزن نوشته نمی‌شه.
  REF_PIN=... python3 tools/ref.py pack DIR refs/x.bin
  REF_PIN=... python3 tools/ref.py open refs/x.bin DIR       (اگه فایل این‌جا نباشه خودش از شاخهٔ scans می‌گیره)
  python3 tools/ref.py store refs/x.bin                      (فایل سنگین رو می‌فرسته به شاخهٔ scans و از این‌جا برمی‌داره)
هر فایل کاریِ بالای ۵ مگ (اسکن‌ها) باید با store بره توی scans، چون هرچی توی main باشه جزو سقف ۱ گیگ سایت حساب می‌شه.
"""
import hashlib, io, os, secrets, subprocess, sys, tempfile, zipfile
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
key = lambda salt: hashlib.pbkdf2_hmac('sha256', os.environ['REF_PIN'].encode(), salt, 600000, 32)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def git(*c, cwd=ROOT, **k): return subprocess.run(['git', *c], cwd=cwd, check=True, capture_output=True, **k).stdout
def scan(path):
    rel = os.path.relpath(os.path.abspath(path), ROOT).replace(os.sep, '/')
    git('fetch', '-q', '--depth=1', 'origin', 'scans')
    return git('show', 'FETCH_HEAD:' + rel)
if len(sys.argv) < 3: sys.exit(__doc__)
cmd, a, b = (sys.argv[1:4] + [None])[:3]
if cmd == 'pack':
    m = io.BytesIO()
    with zipfile.ZipFile(m, 'w', zipfile.ZIP_DEFLATED) as z:
        for f in sorted(os.listdir(a)): z.write(os.path.join(a, f), f)
    s, iv = secrets.token_bytes(16), secrets.token_bytes(12)
    os.makedirs(os.path.dirname(b) or '.', exist_ok=True)
    open(b, 'wb').write(s + iv + AESGCM(key(s)).encrypt(iv, m.getvalue(), None))
elif cmd == 'open':
    d = open(a, 'rb').read() if os.path.exists(a) else scan(a)
    zipfile.ZipFile(io.BytesIO(AESGCM(key(d[:16])).decrypt(d[16:28], d[28:], None))).extractall(b)
elif cmd == 'store':
    rel = os.path.relpath(os.path.abspath(a), ROOT).replace(os.sep, '/'); w = tempfile.mkdtemp()
    git('fetch', '-q', '--depth=1', 'origin', 'scans'); git('worktree', 'add', '-q', '--detach', w, 'FETCH_HEAD')
    try:
        os.makedirs(os.path.dirname(os.path.join(w, rel)), exist_ok=True)
        open(os.path.join(w, rel), 'wb').write(open(a, 'rb').read())
        git('add', '-f', rel, cwd=w); git('commit', '-q', '-m', 'اسکن: ' + rel, cwd=w); git('push', '-q', 'origin', 'HEAD:scans', cwd=w)
    finally: git('worktree', 'remove', '--force', w)
    os.remove(a); print('رفت توی شاخهٔ scans:', rel)
