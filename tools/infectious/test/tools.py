"""همهٔ ابزارها با انگشت شبیه‌سازی‌شده.  tools.py FILE [out-prefix]"""
import json, sys
from playwright.sync_api import sync_playwright
f = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else '/tmp/inf-'
with sync_playwright() as p:
    b = p.chromium.launch(); c = b.new_context(viewport={'width': 412, 'height': 880}, device_scale_factor=1.3, is_mobile=True, has_touch=True)
    pg = c.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('dialog', lambda d: d.accept()); cdp = c.new_cdp_session(pg); E = pg.evaluate; W = pg.wait_for_timeout
    LS = lambda k: E("k=>JSON.parse(localStorage.getItem('inf-qb:v1:'+k))", k)
    def show(sel, i=0):
        E("([s,i])=>{window.__e=document.querySelectorAll(s)[i]}", [sel, i]); ok = 0
        for k in range(60):
            d = E("(()=>{var r=window.__e.getBoundingClientRect(),d=r.top+Math.min(r.height,500)/2-innerHeight*.42;window.scrollBy(0,d);return Math.abs(d)})()"); W(120); ok = ok + 1 if d < 3 else 0
            if ok > 2: break
    def word(sel, i, n=1): return E("""([s,i,n])=>{var e=document.querySelectorAll(s)[i],w=document.createTreeWalker(e,4),t,k=0;while(t=w.nextNode()){if(t.parentElement.closest('.ui,.h,.dam'))continue;var m,re=/[\\u0600-\\u06ff\\u200c]{3,}/g;while(m=re.exec(t.nodeValue)){if(++k===n){var r=document.createRange();r.setStart(t,m.index);r.setEnd(t,m.index+m[0].length);var b=r.getBoundingClientRect();return {x:b.left+b.width/2,y:b.top+b.height/2,t:m[0],l:b.left,r:b.right}}}}}""", [sel, i, n])
    def dbl(x, y): pg.touchscreen.tap(x, y); W(90); pg.touchscreen.tap(x, y); W(350)
    def swipe(x1, x2, y):
        T = lambda t, x: cdp.send('Input.dispatchTouchEvent', {'type': t, 'touchPoints': [] if t == 'touchEnd' else [{'x': x, 'y': y}]})
        T('touchStart', x1)
        for k in range(1, 9): T('touchMove', x1 + (x2 - x1) * k / 8); W(16)
        T('touchEnd', x2); W(500)
    M = lambda s: E("s=>[...document.querySelectorAll(s+' mark.hl')].map(m=>m.className.slice(-1)+':'+m.textContent)", s)
    pg.goto('file://' + f); W(2500)
    # ۱) سؤال، نشان
    show('#ch4-q1 .opts li', 0); pg.locator('#ch4-q1 .opts li').nth(0).tap(); W(300); pg.locator('#ch4-q1 .star').tap(); print('quiz', LS('ans'), LS('bm'), E("document.querySelector('#ch4-q1 .q-res').textContent"))
    # ۲) دو تپ، کشیدن، پاک کردن با برگشت
    show('#ch4-q1 .exp p', 0); w = word('#ch4-q1 .exp p', 0, 2); dbl(w['x'], w['y']); print('double tap', w['t'], M('#ch4-q1'))
    show('#ch4-q1 .exp p', 1); w = word('#ch4-q1 .exp p', 1, 3); swipe(w['r'] - 2, w['l'] - 70, w['y']); print('swipe', M('#ch4-q1'))
    a = E("(()=>{var m=[...document.querySelectorAll('#ch4-q1 .exp p:nth-of-type(2) mark.hl')][0].getBoundingClientRect();return [m.left,m.right,m.top+m.height/2]})()"); swipe(a[0] + 3, a[0] + 45, a[2]); print('trim', M('#ch4-q1'))
    # ۳) کادر نئونی روی جای خالی
    show('#ch4-q1 .starbox'); r = E("(()=>{var b=window.__e.getBoundingClientRect();return [b.left+4,b.bottom-4]})()"); dbl(*r); print('box', LS('box'))
    # ۴) تیتر بالای جدول + داخل همان جدول
    t = E("""()=>{var r=[...document.querySelectorAll('.exp:not(.pdfx)>.tw')].map(t=>{var p=t.previousElementSibling;return p&&p.matches('.xh,.tcap,.sumh')&&t.closest('.q')?t.closest('.q').id:null}).filter(Boolean);return r[0]}"""); print('table in', t)
    show('#%s .show' % t); pg.locator('#%s .show' % t).tap(); W(300)
    s = '#%s .exp>.xh:has(+.tw),#%s .exp>.tcap:has(+.tw),#%s .exp>.sumh:has(+.tw)' % (t, t, t); show(s); w = word(s, 0, 1); swipe(w['r'] - 1, w['l'] - 110, w['y'])
    show('#%s .tw td' % t, 2); w = word('#%s .tw' % t, 0, 9); dbl(w['x'], w['y']); print('title+inside', M('#' + t))
    # ۵) رمز
    pg.tap('#hlDotR'); W(200); print('dot', LS('act'), LS('hr')); show('#ch4-q1 .exp p', 2); w = word('#ch4-q1 .exp p', 2, 1); swipe(w['r'] - 1, w['l'] - 80, w['y']); pg.tap('#hlDotR'); W(200)
    show('#ch4-q1 .exp li', 0); w = word('#ch4-q1 .exp li', 0, 1); dbl(w['x'], w['y']); w = word('#ch4-q1 .exp li', 0, 5); dbl(w['x'], w['y']); pg.tap('#hlDot'); print('ramz', M('#ch4-q1'))
    # ۶) تموم شد، نوت
    show('#ch4-s1 .ckp'); pg.locator('#ch4-s1 .ckp button:not(.rva)').tap(); print('done', LS('done'))
    show('#ch4-q1 .exp p', 1); pg.tap('#noteBtn'); W(300); w = word('#ch4-q1 .exp p', 1, 2); pg.touchscreen.tap(w['x'], min(w['y'], 380)); W(400)
    pg.fill('#noteEd textarea', '**آبسه** در مردان میانسال\n- درمان کلیندامایسین\n\n| روش | یافته |\n|---|---|\n| CXR | کاویته |'); pg.screenshot(path=out + 'noteed.png'); pg.tap('#noteEd [data-e=ok]'); W(900); pg.screenshot(path=out + 'note.png')
    print('note', E("(()=>{var u=document.querySelector('.unote');return [u.previousElementSibling.textContent.slice(0,30),u.parentElement.className,Object.keys(localStorage).filter(k=>k.includes('note:'))]})()"))
    # ۷) کشو
    pg.tap('#navBtn'); W(500); pg.screenshot(path=out + 'toc.png'); pg.tap('.tabs [data-t=mk]')
    for m in ('hl', 'rz', 'nt', 'bm', 'wr'):
        pg.tap('.sub-tabs [data-m=%s]' % m); W(300); x = pg.query_selector_all('#mkList .mkc:not(.open) .mkh')
        if x: x[0].tap(); W(200)
        pg.screenshot(path=out + m + '.png'); print(m, E("[...document.querySelectorAll('#mkList li')].map(l=>l.innerText.replace(/\\n+/g,' / ').slice(0,170)).slice(0,9)"))
    CP = "s=>{var t=null;navigator.clipboard.writeText=x=>{t=x;return Promise.resolve()};document.querySelector(s).click();return t}"
    print('--- copy normal\n', E(CP, '#btnExport')[:1800]); print('--- copy ramz\n', E(CP, '#btnExportR')); pg.tap('.tabs [data-t=st]'); W(300); pg.screenshot(path=out + 'st.png')
    print('fcb hidden', E("getComputedStyle(document.querySelector('.fcb')).display")); E("document.querySelector('#swFcOn').click()"); E("document.querySelector('.dr-x').click()")
    # ۸) فلش‌کارت (بعد از روشن کردن)، جای‌خالی، تمرکز
    show('#ch7-jsum .fcb'); pg.locator('#ch7-jsum .fcb button').tap(); W(400); pg.screenshot(path=out + 'fc.png'); print('fc', E("document.querySelector('.fc-box').innerText.slice(0,160)")); E("document.querySelector('#fc').hidden=true"); E("document.querySelector('#swFcOn').click()")
    E("document.querySelector('.modes [data-mode=cloze]').click()"); show('#ch4-q1 .exp p', 4); pg.screenshot(path=out + 'cloze.png'); E("document.querySelector('.modes [data-mode=cloze]').click()")
    E("document.querySelector('.modes [data-mode=focus]').click()"); show('#ch4-q1 .exp p', 1); W(500); pg.screenshot(path=out + 'focus.png'); print('fx', E("[...document.querySelectorAll('.fx')].map(x=>x.className+'|'+x.textContent.slice(0,30))")); E("document.querySelector('.modes [data-mode=focus]').click()")
    # ۹) درسنامه و برگشت به جمع‌بندی
    for i in (0, 9, 40, 120):
        show('.sgo', i); y = E("Math.round(window.__e.getBoundingClientRect().top)"); h = E("window.__e.getAttribute('href')"); E("window.__e.click()"); W(1500)
        r = E("h=>Math.round(document.querySelector(h).getBoundingClientRect().top)", h); btn = E("!document.getElementById('sumBack').hidden"); pg.screenshot(path=out + 'back.png'); pg.tap('#sumBack'); W(1300); print('to', h, r, 'btn', btn, 'back', y, E("Math.round(window.__e.getBoundingClientRect().top)"))
    # ۱۰) هایلایتِ داخل پاسخِ ریست‌شده: پاسخ خودش باز می‌شود
    E("document.querySelector('#ch4-q1 .q-again').click()"); W(200); print('answer hidden', E("getComputedStyle(document.querySelector('#ch4-q1 .ans')).display")); pg.tap('#navBtn'); W(400); pg.tap('.tabs [data-t=mk]'); pg.tap('.sub-tabs [data-m=hl]'); W(200)
    E("(()=>{var k=document.querySelector('#ch4-q1 mark.hl').getAttribute('data-i');[...document.querySelectorAll('#mkList a[data-hl]')].filter(a=>a.getAttribute('data-hl')===k)[0].click()})()"); W(1500); print('jump into hidden answer', E("[getComputedStyle(document.querySelector('#ch4-q1 .ans')).display,Math.round(document.querySelector('#ch4-q1 mark.hl').getBoundingClientRect().top),localStorage.getItem('inf-qb:v1:ans')]"))
    show('.bookfig img', 3); W(600); print('fig', E("[window.__e.src.length>2000,window.__e.naturalWidth]")); E("window.__e.click()"); W(300); print('viewer', E("!document.getElementById('figv').hidden")); E("document.querySelector('#figv .x').click()")
    # ۱۱) تم، جای مطالعه، چرخاندن
    show('#ch5-q3 .stem'); W(700); ty = E("Math.round(window.__e.getBoundingClientRect().top)"); E("document.getElementById('themeBtn').click()"); W(300); print('theme', LS('theme'), E("document.documentElement.className"))
    G = "Math.round(document.querySelector('#ch5-q3 .stem').getBoundingClientRect().top)"
    pg.reload(); W(3000); print('reopen', ty, E(G), 'marks', E("document.querySelectorAll('mark.hl').length"), 'notes', E("document.querySelectorAll('.unote').length"), 'bx', E("document.querySelectorAll('.bx').length")); pg.set_viewport_size({'width': 900, 'height': 405}); W(3000); print('turned', E(G))
    pg.set_viewport_size({'width': 412, 'height': 880}); W(1500); print('fig lazy', E("[document.querySelectorAll('.bookfig img[data-src]').length,document.querySelectorAll('.bookfig img').length]"))
    print('fs', E("getComputedStyle(document.documentElement).fontSize"), E("(document.querySelectorAll('.fsb')[1].click(),getComputedStyle(document.documentElement).fontSize)")); print('ERRORS', errs); b.close()
