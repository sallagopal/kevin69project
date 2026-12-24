"""همهٔ ابزارها با انگشت شبیه‌سازی‌شده.  tools.py FILE [out-prefix]"""
import asyncio,sys,json
from playwright.async_api import async_playwright
f=sys.argv[1];out=sys.argv[2] if len(sys.argv)>2 else '/tmp/eye-'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        c=await b.new_context(viewport={'width':412,'height':880},device_scale_factor=1.3,is_mobile=True,has_touch=True)
        pg=await c.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
        cdp=await c.new_cdp_session(pg)
        E=pg.evaluate; W=pg.wait_for_timeout
        LS=lambda k:E("k=>JSON.parse(localStorage.getItem('eye-testbook:v1:'+k))",k)
        async def show(sel,i=0):
            await E("([s,i])=>{var e=document.querySelectorAll(s)[i];window.__e=e}",[sel,i])
            ok=0
            for k in range(80):
                d=await E("(()=>{var e=window.__e,r=e.getBoundingClientRect(),d=r.top+Math.min(r.height,500)/2-innerHeight*.42;window.scrollBy(0,d);return Math.abs(d)})()");await W(160)
                ok=ok+1 if d<3 else 0
                if ok>3: break
        async def word(sel,i,n=1):   # مرکز n-اُمین کلمه
            return await E("""([s,i,n])=>{var e=document.querySelectorAll(s)[i],w=document.createTreeWalker(e,4),t,k=0;while(t=w.nextNode()){if(t.parentElement.closest('.ui,.k,.h,.dam'))continue;var m,re=/[\\u0600-\\u06ff\\u200c]{3,}/g;while(m=re.exec(t.nodeValue)){if(++k===n){var r=document.createRange();r.setStart(t,m.index);r.setEnd(t,m.index+m[0].length);var b=r.getBoundingClientRect();return {x:b.left+b.width/2,y:b.top+b.height/2,t:m[0],l:b.left,r:b.right}}}}}""",[sel,i,n])
        async def dbl(x,y):
            await pg.touchscreen.tap(x,y);await W(90);await pg.touchscreen.tap(x,y);await W(350)
        async def swipe(x1,x2,y):
            T=lambda t,x:cdp.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[] if t=='touchEnd' else [{'x':x,'y':y}]})
            await T('touchStart',x1)
            for k in range(1,9): await T('touchMove',x1+(x2-x1)*k/8);await W(16)
            await T('touchEnd',x2);await W(500)
        await pg.goto('file://'+f);await W(2500)
        n0=len(await LS('hl') or [])
        # ۱) دو تپ و کشیدن، هایلایت معمولی
        L='#c1-s1 .hcard>ul>li'
        await show(L,0);w=await word(L,0,2);await dbl(w['x'],w['y']);print('double tap word',w['t'],'->',[x['c'] for x in await LS('hl')], await E("[...document.querySelectorAll('mark.hl')].map(m=>m.textContent)"))
        await show('#c1-s2 .damrow',0);w=await word('#c1-s2 .damrow',0,2);await swipe(w['r']-2,w['l']-90,w['y']);print('swipe',await E("[...document.querySelectorAll('#c1-s2 mark.hl')].map(m=>m.textContent)"))
        a=await E("(()=>{var m=[...document.querySelectorAll('#c1-s2 mark.hl')][0].getBoundingClientRect();return [m.left,m.right,m.top+m.height/2]})()");await swipe(a[0]+3,a[0]+60,a[2]);print('swipe back trims',await E("[...document.querySelectorAll('#c1-s2 mark.hl')].map(m=>m.textContent)"))
        # ۲) کادر نئونی روی جای خالی (بند، و کادر .ebox)
        for q in ('#c1-s2 .damrow','#c1-s3 .ebox.fxb'):
            await show(q,0);r=await E("(()=>{var b=window.__e.getBoundingClientRect();return [b.left+5,b.bottom-5]})()");await dbl(*r);print('box',await LS('box'))
        # ۳) تیتر بالای جدول + داخل همان جدول، و متن ساده داخل کارت و کادر
        t=await E("""()=>{var o=[];document.querySelectorAll('main .hcard>h4+.tw,main .ebox>.ebox-t+.tw,main .hcard>h4+.flow').forEach((w,i)=>{var h=w.previousElementSibling;h.setAttribute('data-tt',i);w.setAttribute('data-tw',i);o.push([i,w.closest('.topic').id,h.className,h.textContent.slice(0,40),w.className])});return o}""");print('titled tables',len(t),t[:4])
        for x in [t[0],next(y for y in t if y[2]=='ebox-t')]:
            h='[data-tt="%d"]'%x[0];await show(h);w=await word(h,0,1);await swipe(w['r']-1,max(12,w['l']-120),w['y'])
            c_='[data-tw="%d"] td'%x[0]
            for k in range(1,8):
                w=await word(c_,k,1)
                if w: await show(c_,k);w=await word(c_,k,1);await dbl(w['x'],w['y']);break
        await show('#c1-sum-2 .warnline');w=await word('#c1-sum-2 .warnline',0,2);await dbl(w['x'],w['y'])
        await show('#c1-sum-6 .cards>div',1);w=await word('#c1-sum-6 .cards>div',1,2);await dbl(w['x'],w['y'])
        # ۴) هایلایت رمز
        await pg.tap('#hlDotR');await W(200);print('dot',await LS('act'),await LS('hr'))
        s='#c2-s3 h3';await show(s,0);w=await word(s,0,1);await swipe(w['r']-1,w['l']-20,w['y'])
        s='#c2-s3 .hcard>h4';await show(s,0);w=await word(s,0,1);await swipe(w['r']-1,max(12,w['l']-60),w['y'])
        await pg.tap('#hlDotR');await W(200)
        s='#c2-s3 .hcard li';await show(s,0);w=await word(s,0,2);await dbl(w['x'],w['y']);w=await word(s,0,5);await dbl(w['x'],w['y'])
        await pg.tap('#hlDot')
        # ۵) تست، نشان
        await show('#c1-q1 ol.opts li',1);await pg.locator('#c1-q1 ol.opts li').nth(1).tap();await W(300);await pg.locator('#c1-q1 .star').tap();print('quiz',await LS('ans'),await LS('bm'),await E("document.querySelector('#c1-q1 .q-res').textContent"))
        await show('.pre');print('pre',await E("document.querySelectorAll('.pre').length"),await E("document.querySelector('.pre').textContent.slice(0,90)"));await pg.screenshot(path=out+'pre.png')
        await show('.ckp');await pg.locator('.ckp button:not(.rva)').first.tap();print('done',await LS('done'))
        # ۶) نوت
        await show('#c1-s3 .hcard li',0);w=await word('#c1-s3 .hcard li',0,2);await pg.tap('#noteBtn');await W(300);await pg.touchscreen.tap(w['x'],min(w['y'],380));await W(400)
        await pg.fill('#noteEd textarea','**کوشینگ** یعنی ICP بالا\n- فشار بالا\n- HR پایین\n\n| علامت | معنی |\n|---|---|\n| GCS 8 | اینتوبیشن |');await pg.screenshot(path=out+'noteed.png');await pg.tap('#noteEd [data-e=ok]');await W(900);await pg.screenshot(path=out+'note.png')
        print('note',await E("(()=>{var u=document.querySelector('.unote');return [u.previousElementSibling&&u.previousElementSibling.className,u.parentElement.className,Object.keys(localStorage).filter(k=>k.includes('note:'))]})()"))
        # ۷) کشو
        await pg.tap('#navBtn');await W(500);await pg.screenshot(path=out+'toc.png')
        await pg.tap('.tabs [data-t=mk]')
        for m in ('hl','rz','nt','bm','wr'):
            await pg.tap('.sub-tabs [data-m=%s]'%m);await W(300)
            for x in await pg.query_selector_all('#mkList .mkc:not(.open) .mkh'):
                await x.tap();await W(200);await pg.screenshot(path=out+m+'.png');break
            else: await pg.screenshot(path=out+m+'.png')
            print(m,await E("[...document.querySelectorAll('#mkList li')].map(l=>l.innerText.replace(/\\n+/g,' / ').slice(0,150)).slice(0,9)"))
        COPY="s=>{var t=null;navigator.clipboard.writeText=x=>{t=x;return Promise.resolve()};document.querySelector(s).click();return t}"
        print('--- copy normal\n',(await E(COPY,'#btnExport'))[:2600]);print('--- copy ramz\n',await E(COPY,'#btnExportR'))
        await pg.tap('.tabs [data-t=st]');await W(300);await pg.screenshot(path=out+'st.png')
        await E("document.querySelector('.dr-x').click()")
        # ۸) فلش‌کارت، جای‌خالی، تمرکز
        await show('#c1-s3 .fcb');await pg.locator('#c1-s3 .fcb button').tap();await W(400);await pg.screenshot(path=out+'fc.png');print('fc',await E("document.querySelector('.fc-box').innerText.slice(0,160)"));await E("document.querySelector('#fc').hidden=true")
        await E("document.querySelector('.modes [data-mode=cloze]').click()");await show('#c1-s2 .damrow',0);await pg.screenshot(path=out+'cloze.png');await E("document.querySelector('.modes [data-mode=cloze]').click()")
        await E("document.querySelector('.modes [data-mode=focus]').click()");await show('#c1-s2 .damrow',0);await W(500);await pg.screenshot(path=out+'focus.png');print('fx',await E("document.querySelectorAll('.fx').length"));await E("document.querySelector('.modes [data-mode=focus]').click()")
        # ۹) برگشت به جمع‌بندی
        await show('#c8-jsum .sgo',3);y=await E("Math.round(window.__e.getBoundingClientRect().top)");h=await E("window.__e.getAttribute('href')");await E("window.__e.click()");await W(1800);print('to',h,await E("h=>Math.round(document.querySelector(h).getBoundingClientRect().top)",h),'btn',await E("!document.getElementById('sumBack').hidden"));await pg.screenshot(path=out+'back.png');await pg.tap('#sumBack');await W(1800);print('back',y,await E("Math.round(window.__e.getBoundingClientRect().top)"))
        # ۱۰) تم و جای مطالعه
        await show('#c5-s4 .hcard li',2);await W(600);print('pos',await LS('pos'));ty=await E("Math.round(window.__e.getBoundingClientRect().top)")
        await E("document.getElementById('themeBtn').click()");await W(300);print('theme',await LS('theme'),await E("document.documentElement.className"))
        await pg.reload();await W(3000);print('same place after reopen',ty,await E("Math.round(document.querySelectorAll('#c5-s4 .hcard li')[2].getBoundingClientRect().top)"),'marks',await E("document.querySelectorAll('mark.hl').length"),'notes',await E("document.querySelectorAll('.unote').length"))
        await pg.set_viewport_size({'width':900,'height':405});await W(3500);print('turned: same place',await E("Math.round(document.querySelectorAll('#c5-s4 .hcard li')[2].getBoundingClientRect().top)"))
        print('fig lazy',await E("[document.querySelectorAll('.bookfig img[data-src]').length,document.querySelectorAll('.bookfig img').length]"))
        await show('.bookfig img',0);await W(400);await E("window.__e.click()");await W(300);print('viewer',await E("!document.getElementById('figv').hidden"))
        print('ERRORS',errs);await b.close()
asyncio.run(main())
