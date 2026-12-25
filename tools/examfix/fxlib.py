#!/usr/bin/env python3
"""ابزار مشترک «بازبینی آزمون‌ها» (tools/examfix). راهنما: GUIDE.md
رمزها از محیط خوانده می‌شوند: PIN (رمز شخصی) و PUB (رمز عمومی). هیچ رمزی در فایل نوشته نشود.
پوشهٔ کار بیرون از مخزن است: FX_WORK (پیش‌فرض /home/claude/fxwork)/<درس>/
"""
import base64, json, os, re, subprocess, sys
import cv2, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); T = os.path.dirname(H); ROOT = os.path.dirname(T)
sys.path.insert(0, T)
WORK = os.environ.get('FX_WORK', '/home/claude/fxwork')
FA = str.maketrans('۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩', '01234567890123456789')
LET = 'الف ب ج د'.split()
SCALE, QUALITY, PAD = 0.62, 55, 12      # همان اندازه و کیفیتی که برش اصلی آزمون‌ها دارد


def wdir(c, *sub):
    d = os.path.join(WORK, c, *sub); os.makedirs(d, exist_ok=True); return d


def load(c):
    """کتاب کاملِ درس از خود کتابخونه (همیشه تازه). برمی‌گرداند: (m, pm, book)"""
    import exams
    return exams.full(c)


def save(m, pm, book):
    import exams
    exams.put(book, m, pm)


def questions(book):
    """همهٔ سؤال‌ها با جایشان: (سِت، شمارهٔ سؤال در سِت از ۱، سؤال)"""
    for s in book['sets']:
        for n, q in enumerate(s['q'], 1): yield s, n, q


def where(book):
    """شناسه ← «منبع | عنوان سِت | شماره»"""
    return {q['i']: f"{s['s']} | {s['t']} | {n}" for s, n, q in questions(book)}


def typed(q): return 'h' in q


def dec(x):
    """عکس base64 (با یا بدون data:) ← آرایهٔ خاکستری؛ اگر باز نشود None"""
    try: return cv2.imdecode(np.frombuffer(base64.b64decode(x.split(',')[-1]), np.uint8), cv2.IMREAD_GRAYSCALE)
    except Exception: return None


def enc(im, like=None):
    """آرایه ← رشتهٔ webp مثل بقیهٔ عکس‌های کتاب. like: یک عکس قدیمی همان کتاب تا پیشوند data: مثل آن باشد"""
    ok, b = cv2.imencode('.webp', im, [cv2.IMWRITE_WEBP_QUALITY, QUALITY]); assert ok
    s = base64.b64encode(b.tobytes()).decode()
    return (like.split(',')[0] + ',' + s) if like and ',' in like[:60] else s


def pieces(q):
    """تکه‌عکس‌های سؤال: (بخش 'q' یا 'a'، شمارهٔ تکه، رشته)"""
    for p in ('q', 'a'):
        for j, x in enumerate(q.get(p) or []):
            if isinstance(x, str) and len(x) > 200: yield p, j, x


# ---------- خط‌ها و نشانه‌های خرابی ----------
def bands(ink, gap=2, minh=3):
    """نوارهای افقی جوهر: [(y0,y1)]"""
    rows = ink.sum(1) >= 2; out = []; y = 0; n = len(rows)
    while y < n:
        if rows[y]:
            s = y
            while y < n and (rows[y] or (gap > 1 and rows[y:y + gap].any())): y += 1
            if y - s >= minh: out.append((s, y))
        else: y += 1
    return out


def _bf(ink, s, e):
    sub = ink[s:e]; cols = np.where(sub.sum(0) > 0)[0]
    if not len(cols): return dict(w=0, big=1.0, rowmax=1.0, per=0.0)
    w = cols[-1] - cols[0] + 1; sub = np.ascontiguousarray(sub[:, cols[0]:cols[-1] + 1])
    n, _, st, _ = cv2.connectedComponentsWithStats(sub, connectivity=8)
    ar = st[1:, cv2.CC_STAT_AREA]; ww = st[1:, cv2.CC_STAT_WIDTH]
    return dict(w=int(w), big=float(ar[ww >= 14].sum() / max(ar.sum(), 1)), rowmax=float(sub.sum(1).max() / w), per=(n - 1) * 100 / w)


def damaged(im):
    """خط‌های فارسی‌ای که ردیف‌های خط کرسی‌شان پاک شده (حروف نقطه‌نقطه دیده می‌شوند): [(y0,y1)]
    نشانه: خط به یک نوار بالایی ۷ تا ۱۵ پیکسلی و یک نوار پایینیِ کم‌جوهر ۴ تا ۱۰ پیکسلی شکسته و بینشان ۲ تا ۶ ردیف کاملاً سفید است."""
    ink = (im < 150).astype(np.uint8); B = bands(ink); out = []
    for i in range(len(B) - 1):
        (s, e), (s2, e2) = B[i], B[i + 1]
        if not (7 <= e - s <= 15 and 2 <= s2 - e <= 6 and 4 <= e2 - s2 <= 10): continue
        a, b = _bf(ink, s, e), _bf(ink, s2, e2)
        if a['w'] >= 200 and b['w'] >= 150 and a['big'] <= .08 and a['rowmax'] < .33 and b['rowmax'] < .33 and a['per'] >= 7 and b['per'] <= 8.5:
            out.append((int(s), int(e2)))
    return out


def edge_cut(im):
    """خطی که لبهٔ برش از وسطش رد شده. برمی‌گرداند: {'top':(y0,y1)} و/یا {'bottom':(y0,y1)} (محدودهٔ همان تکه‌خط)"""
    ink = (im < 150).astype(np.uint8); h = im.shape[0]; B = bands(ink, gap=3, minh=2); out = {}
    if not B: return out
    full = [e - s for s, e in B if 14 <= e - s <= 30]; ref = float(np.median(full)) if full else 20.0
    s, e = B[0]
    if s <= 1 and ink[:2].sum() >= 12 and _bf(ink, s, e)['w'] >= 60 and _bf(ink, s, e)['rowmax'] < .8: out['top'] = (int(s), int(e))
    s, e = B[-1]
    if e >= h - 1 and ink[-2:].sum() >= 12 and _bf(ink, s, e)['w'] >= 60 and _bf(ink, s, e)['rowmax'] < .8: out['bottom'] = (int(s), int(e))
    return out


def side_cut(im):
    """جوهر چسبیده به لبهٔ راست یا چپ عکس (حرفی که نصفه بریده شده): ['right'] / ['left']"""
    ink = (im < 150); out = []
    for name, col in (('right', ink[:, -2:]), ('left', ink[:, :2])):
        rows = col.any(1); n = int(rows.sum())
        if n >= 6 and n < .5 * len(rows): out.append(name)      # خط عمودیِ کادر (بیش از نصف ارتفاع) حساب نمی‌شود
    return out


def text_lines(im):
    """خط‌های متن (نوارهای ۱۲ پیکسل به بالا؛ دو نیمهٔ یک خط خراب یکی حساب می‌شود): [(y0,y1,x0,x1)]"""
    ink = (im < 150).astype(np.uint8); out = []
    for s, e in bands(ink, gap=7, minh=10):
        cols = np.where(ink[s:e].sum(0) > 0)[0]
        if len(cols) and cols[-1] - cols[0] >= 25 and ink[s:e].sum(1).max() < .85 * (cols[-1] - cols[0] + 1): out.append((int(s), int(e), int(cols[0]), int(cols[-1])))
    return out


def starts_ok(im):
    """آیا عکس سؤال با خطِ شماره‌دار شروع می‌شود؟ شمارهٔ سؤال از بقیهٔ خط‌ها به راست بیرون زده است،
    پس خط اول باید راست‌ترین خط عکس باشد. اگر نباشد، بالای عکس چیزی از سؤال قبل مانده یا سرِ سؤال بریده شده."""
    L = text_lines(im)
    if len(L) < 2: return True
    return L[0][3] >= max(l[3] for l in L) - 9


def same_top(a, b, hh=None):
    """آیا تکهٔ a همان بالای تکهٔ b است؟ (تکهٔ سرگردانی که خط اول سؤال بعد را دوباره آورده) ← بیشترین همبستگی"""
    if a is None or b is None: return 0.0
    hh = hh or min(a.shape[0], b.shape[0]); t = a[:hh]; r = b[:hh + 14]
    wd = min(t.shape[1], r.shape[1]) - 8
    if wd < 60 or t.shape[0] < 8: return 0.0
    t = t[:, t.shape[1] - wd:]; r = r[:, max(0, r.shape[1] - wd - 16):]      # متن راست‌چین است
    if r.shape[0] < t.shape[0] or r.shape[1] < t.shape[1]: return 0.0
    return float(cv2.matchTemplate(r, t, cv2.TM_CCOEFF_NORMED).max())


# ---------- OCR ----------
def ocr(im, lang='fas+eng', psm=6):
    """متن یک تکه‌عکس با تسرکت (تکه ۱٫۶ برابر بزرگ می‌شود تا به ۲۰۰ dpi برگردد)"""
    big = cv2.resize(im, None, fx=1 / SCALE, fy=1 / SCALE, interpolation=cv2.INTER_CUBIC)
    big = cv2.copyMakeBorder(big, 20, 20, 20, 20, cv2.BORDER_CONSTANT, value=255)
    ok, b = cv2.imencode('.png', big)
    r = subprocess.run(['tesseract', 'stdin', 'stdout', '-l', lang, '--psm', str(psm)], input=b.tobytes(), capture_output=True)
    return r.stdout.decode('utf-8', 'ignore')


def norm(t):
    t = t.replace('\u200c', ' ').replace('\u200f', '').replace('\u200e', '').replace('ي', 'ی').replace('ك', 'ک').replace('ة', 'ه').replace('أ', 'ا').replace('إ', 'ا').replace('ؤ', 'و')
    t = re.sub('[\u064b-\u0652\u0640]', '', t).translate(FA)
    return re.sub(r'[ \t]+', ' ', t)


def strip_tags(h):
    h = re.sub(r'<img[^>]*>', ' [عکس] ', h or ''); h = re.sub(r'<br\s*/?>|</p>|</div>|</li>|</tr>', '\n', h); h = re.sub(r'<[^>]+>', '', h)
    return h.replace('&nbsp;', ' ').replace('&lt;', '<').replace('&gt;', '>').replace('&amp;', '&')


OPT = re.compile(r'^\W{0,3}(الف|ب|ج|د)\s?[\)\]\}]')
MARK = re.compile(r'گزینه\s*(الف|ب|ج|د)\s*(?:پاسخ\s*)?صحیح')


def sheet(tiles, path, width=900, label=True):
    """برگهٔ نمونه برای دیدن: tiles = [(برچسب لاتین، عکس)]"""
    out = []
    for lab, t in tiles:
        if t is None or t.size == 0: continue
        if t.shape[1] > width: t = cv2.resize(t, (width, int(t.shape[0] * width / t.shape[1])), interpolation=cv2.INTER_AREA)
        t = cv2.copyMakeBorder(t, 20 if label else 2, 4, 0, width - t.shape[1], cv2.BORDER_CONSTANT, value=222)
        if label: cv2.putText(t, lab, (5, 15), cv2.FONT_HERSHEY_SIMPLEX, .45, 0, 1)
        out.append(t)
    if out: cv2.imwrite(path, np.vstack(out))
    return len(out)
