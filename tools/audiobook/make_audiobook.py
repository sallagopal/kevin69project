#!/usr/bin/env python3
"""Turn the output of book_audio.py into a locked audiobook in the library (hidden shelf, personal PIN).

Input folder (the book's  <book>_audio  folder from book_audio.py, or the files Salla uploads):
  - one mp3 per chapter                     "<name> - 01 - <title>.mp3" ...
  - "<name> - index.json"                   chapters, their sections (start second, pages)
  - text_pXXXX-YYYY.txt files (optional)    used to name each section by its topics

Usage (from the repo root):
  python3 tools/audiobook/make_audiobook.py DIR --pin 'PERSONAL_PIN' --id ent-audio --title "گوش و حلق و بینی" \
      [--kick "کتاب صوتی — QB Series"] [--color "#1f5c7a"] [--acc "#e0798f"] [--icon headphones]

Audio is re-encoded to Opus 24 kb/s mono (clear for speech, about 10 MB per hour), encrypted with the
personal key (books/h-a<tag>-NN.bin) and the player page is added with tools/lock.py add-hidden.
Needs ffmpeg. Then commit the bins first (a few per push), then books.json + the page.
"""
import argparse, glob, json, os, re, secrets, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import lock  # noqa: E402

SKIP = {"follow up", "preview", "پاتولوژی", "توجه", "نکته", "یادآوری", "تعریف", "عوارض", "اتیولوژی", "پاتوژنز",
        "اپیدمیولوژی", "تظاهرات بالینی", "علائم بالینی", "درمان", "تشخیص", "پیش‌آگهی", "رادیوگرافی", "انواع", "اهمیت",
        "ساختار", "عملکرد"}
BAD = re.compile(r"[=%×■•/]|موسسه|آزمون|دستیاری|پرانترنی|^پاتولوژی |^یافته|^انواع|^محل|^مراحل|^مقایسه|^تفاوت|^نوع |"
                 r"^طبقه|^ب |^تصویر|^شکل|^مناطق|^داروها|^تظاهرات|^عدم |^منشاء|^علل")


def topics(path, chapter_titles):
    """Topic headings of one section, from its text file."""
    if not os.path.exists(path) or os.path.getsize(path) == 0:
        return []
    out = []
    for line in open(path, encoding="utf-8", errors="ignore").read().splitlines():
        t = line.strip()
        if not t or len(t) > 45 or len(t) < 3 or BAD.search(t):
            continue
        if re.match(r"^[\d۰-۹\-–•●!\[\(«*#]|^(الف|ب|ج|د|هـ)\s*\)", t):
            continue
        if t.endswith((".", "؟", "?", ":", "،", "؛")) or ":" in t or "|" in t:
            continue
        if any(w in t for w in ("مراجعه شود", "پاسخ", "فصل", "صفحه", "سئوال", "سوال")):
            continue
        if t.lower() in SKIP or t in chapter_titles:
            continue
        if re.search(r"(عبارتند از|می‌شود|می‌باشد|است|دارد|شوند|کند)$", t):
            continue
        k = re.sub(r"[\s‌ـ\-–]", "", t)
        if any(k in re.sub(r"[\s‌ـ\-–]", "", o) or re.sub(r"[\s‌ـ\-–]", "", o) in k for o in out):
            continue
        if re.fullmatch(r"[A-Za-z0-9 \-()]+", t) and out:
            continue
        out.append(t)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dir")
    ap.add_argument("--pin", required=True)
    ap.add_argument("--id", required=True)
    ap.add_argument("--title", required=True)
    ap.add_argument("--kick", default="کتاب صوتی")
    ap.add_argument("--color", default="#7b2d4f")
    ap.add_argument("--acc", default="#e0798f")
    ap.add_argument("--icon", default="headphones")
    ap.add_argument("--shelf", default="کتاب صوتی")
    a = ap.parse_args()

    idx_path = glob.glob(os.path.join(a.dir, "*index.json"))[0]
    idx = json.load(open(idx_path, encoding="utf-8"))
    d = lock.load()
    k, _ = lock.hidden(d, a.pin)
    tag = secrets.token_hex(4)
    fa = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
    ctitles = {c["title"] for c in idx}
    book = []
    for c in idx:
        src = os.path.join(a.dir, c["file"])
        if not os.path.exists(src):  # uploads may have "_" instead of spaces
            cand = glob.glob(os.path.join(a.dir, f"*{c['chapter']:02d}*.mp3"))
            src = cand[0]
        pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-f", "s16le", "-ac", "1", "-ar", "24000", "-"],
                             capture_output=True, check=True).stdout
        real = len(pcm) / 48000
        scale = real / c["seconds"] if c["seconds"] else 1
        opus = subprocess.run(["ffmpeg", "-v", "error", "-f", "s16le", "-ar", "24000", "-ac", "1", "-i", "-",
                               "-c:a", "libopus", "-b:a", "24k", "-application", "voip", "-f", "ogg", "-"],
                              input=pcm, capture_output=True, check=True).stdout
        name = f"h-a{tag}-{c['chapter']:02d}.bin"
        lock.write_bin(k, opus, name)
        secs = []
        for s in c["sections"]:
            p1, p2 = s["pages"].split("-")
            t = topics(os.path.join(a.dir, f"text_p{int(p1):04d}-{int(p2):04d}.txt"), ctitles)
            secs.append({"start": round(s["start"] * scale, 1), "pages": s["pages"],
                         "title": "، ".join(t[:3]) if t else f"صفحه‌های {p1} تا {p2}".translate(fa)})
        book.append({"n": c["chapter"], "title": c["title"], "file": name, "dur": round(real, 1), "sections": secs})
        print(f"chapter {c['chapter']}: {round(real / 60)} min, {len(opus) // 1024} KB", flush=True)

    total = sum(c["dur"] for c in book)
    h, m = int(total // 3600), round(total % 3600 / 60)
    page = open(os.path.join(HERE, "player.html"), encoding="utf-8").read()
    for key, val in {"__TITLE__": a.title, "__KEY__": "ab-" + a.id, "__MIME__": "audio/ogg; codecs=opus",
                     "__KICK__": a.kick, "__COLOR__": a.color, "__ACC__": a.acc}.items():
        page = page.replace(key, val)
    page = page.replace("/*FONTS*/", open(os.path.join(HERE, "fonts.css"), encoding="utf-8").read())
    page = page.replace("__DATA__", json.dumps(book, ensure_ascii=False))
    out = f"/tmp/{a.id}.html"
    open(out, "w", encoding="utf-8").write(page)
    sub = (f"{len(book)} فصل · " + (f"{h} ساعت و {m} دقیقه" if h else f"{m} دقیقه")).translate(fa)
    meta = {"id": a.id, "title": a.title + " صوتی", "sub": sub, "shelf": a.shelf, "color": a.color, "icon": a.icon}
    subprocess.run([sys.executable, os.path.join(HERE, "..", "lock.py"), "add-hidden", a.pin, out,
                    json.dumps(meta, ensure_ascii=False)], check=True)
    print("done:", meta["title"], sub, "files h-a" + tag + "-NN.bin")


if __name__ == "__main__":
    main()
