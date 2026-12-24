"""ابزارهای کتاب گوارش با انگشت شبیه‌سازی‌شده.  tools.py FILE [out-prefix]"""
import asyncio,sys,json
from playwright.async_api import async_playwright
f=sys.argv[1];out=sys.argv[2] if len(sys.argv)>2 else '/tmp/gi-'
P='gi-book:v1:'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--no-sandbox'])
        c=await b.new_context(viewport={'width':412,'height':880},device_scale_factor=1.3,is_mobile=True,has_touch=True)
        pg=await c.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
        cdp=await c.new_cdp_session(pg)
        E=pg.evaluate; W=pg.wait_for_timeout
        LS=lambda k:E("k=>JSON.parse(localStorage.getItem('%s'+k))"%P,k)
        async def show(sel,i=0):
            await E("([s,i])=>{var e=document.querySelectorAll(s)[i];window.__e=e}",[sel,i]); ok=0
            for k in range(80):
                d=await E("(()=>{var e=window.__e,r=e.getBoundingClientRect(),d=r.top+Math.min(r.height,500)/2-innerHeight*.42;window.scrollBy(0,d);return Math.abs(d)})()");await W(160)
                ok=ok+1 if d<3 else 0
                if ok>3: break
        async def word(sel,i,n=1):
            return await E("""([s,i,n])=>{var e=document.querySelectorAll(s)[i],w=document.createTreeWalker(e,4),t,k=0;while(t=w.nextNode()){if(t.parentElement.closest('.ui,.l,.x100'))continue;var m,re=/[\\u0600-\\u06ff\\u200c]{3,}/g;while(m=re.exec(t.nodeValue)){if(++k===n){var r=document.createRange();r.setStart(t,m.index);r.setEnd(t,m.index+m[0].length);var b=r.getBoundingClientRect();return {x:b.left+b.width/2,y:b.top+b.height/2,t:m[0],l:b.left,r:b.right}}}}}""",[sel,i,n])
        async def dbl(x,y):
            await pg.touchscreen.tap(x,y);await W(90);await pg.touchscreen.tap(x,y);await W(350)
        async def swipe(x1,x2,y):
            T=lambda t,x:cdp.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[] if t=='touchEnd' else [{'x':x,'y':y}]})
            await T('touchStart',x1)
            for k in range(1,9): await T('touchMove',x1+(x2-x1)*k/8);await W(16)
            await T('touchEnd',x2);await W(500)
        await pg.goto('file://'+f);await W(2500)
        R={}
        # ۱) هایلایت معمولی: دو تپ روی کلمه، کشیدن روی دام
        await show('#c1-t1 .blk>p',0);w=await word('#c1-t1 .blk>p',0,3);await dbl(w['x'],w['y']);R['dbl']=await E("[...document.querySelectorAll('mark.hl')].map(m=>m.textContent)")
        await show('#c1-t1 .dam',0);w=await word('#c1-t1 .dam',0,4);await swipe(w['r']-2,w['l']-70,w['y']);R['swipe']=await E("[...document.querySelectorAll('#c1-t1 .dam mark.hl')].map(m=>m.textContent)")
        # ۲) تیتر جدول → خود جدول پیوست می‌شود
        await show('#c1-t1 caption',0);w=await word('#c1-t1 caption',0,1);await swipe(w['r']-1,w['l']-60,w['y'])
        # ۳) تیتر فلوچارت و یک گرهٔ شاخه
        await show('#c1-t1 .algo>.t',0);w=await word('#c1-t1 .algo>.t',0,1);await dbl(w['x'],w['y'])
        await show('#c1-t1 .algo .brn li.st',1);w=await word('#c1-t1 .algo .brn li.st',1,1);await dbl(w['x'],w['y'])
        # ۴) هایلایت رمز
        await pg.tap('#hlDotR');await W(200)
        await show('#c1-t2-s2');w=await word('#c1-t2-s2',0,1);await swipe(w['r']-1,w['l']-40,w['y'])
        await pg.tap('#hlDotR');await W(200)
        await show('#c1-t2 .dam',0);w=await word('#c1-t2 .dam',0,2);await dbl(w['x'],w['y'])
        await pg.tap('#hlDot');R['hl']=len(await LS('hl') or []);R['hr']=len(await LS('hr') or [])
        # ۵) تست، نشان، سؤال قبل از متن، این بخش تموم شد
        await show('#c1-o1 .opts li',1);await pg.locator('#c1-o1 .opts li').nth(1).tap();await W(300);await pg.locator('#c1-o1 .star').tap()
        R['quiz']=[await LS('ans'),await LS('bm'),await E("document.querySelector('#c1-o1 .q-res').textContent")]
        R['pre']=[await E("document.querySelectorAll('.pre').length"),await E("document.querySelectorAll('h3[data-pre]').length"),await E("document.querySelector('.pre li.o-no,.pre li.o-ok')?1:0")]
        await show('.ckp');await pg.locator('.ckp button:not(.rva)').first.tap();R['done']=await LS('done')
        # ۶) نوت
        await show('#c1-t3 .dam',0);w=await word('#c1-t3 .dam',0,2);await pg.tap('#noteBtn');await W(300);await pg.touchscreen.tap(w['x'],min(w['y'],380));await W(400)
        await pg.fill('#noteEd textarea','**SIBO** یعنی B12 پایین و فولات بالا\n- تست: کشت ژژنوم');await pg.tap('#noteEd [data-e=ok]');await W(900)
        R['note']=await E("(()=>{var u=document.querySelector('.unote');return u?[u.previousElementSibling&&u.previousElementSibling.className,Object.keys(localStorage).filter(k=>k.includes('note:')).length]:null})()")
        # ۷) کشو: فهرست، نشان‌ها، آمار
        await pg.tap('#navBtn');await W(500);R['toc']=await E("[...document.querySelectorAll('#dTocl .tcc .tct')].map(e=>e.textContent)")
        await pg.locator('#dTocl .tcc>button').first.tap();await W(300);R['toc-topics']=await E("[...document.querySelectorAll('#dTocl .tcc.open .tcs .tn')].map(e=>e.textContent)")
        await pg.screenshot(path=out+'toc.png')
        await pg.locator('.tabs [data-t=mk]').tap();await W(300);await pg.locator('.sub-tabs [data-m=hl]').tap();await W(500)
        R['hl-list']=await E("(()=>{var l=document.querySelector('#mkList');return [l.querySelectorAll('li').length,l.querySelectorAll('.hlatt table').length,l.querySelectorAll('.hlatt .algo,.hlatt .flow').length]})()")
        await pg.screenshot(path=out+'hl.png')
        await pg.locator('.sub-tabs [data-m=rz]').tap();await W(400);R['rz-list']=await E("document.querySelectorAll('#mkList li').length")
        await pg.locator('.tabs [data-t=st]').tap();await W(300);R['stats']=await E("document.querySelector('#stBox').textContent.replace(/\\s+/g,' ').slice(0,160)")
        await pg.locator('#drawer .dr-x').tap();await W(300)
        # ۸) جای‌خالی، تمرکز، فلش‌کارت، شکل
        R['fc-btn']=await E("document.querySelectorAll('.fcb').length")
        await show('.fig-b',0);await pg.locator('.fig-b').first.tap();await W(500);R['fig']=await E("(()=>{var v=[...document.querySelectorAll('body>div')].filter(d=>!d.hidden&&d.querySelector('img')&&getComputedStyle(d).position==='fixed');return v.length})()")
        await pg.keyboard.press('Escape');await E("document.querySelectorAll('[data-fv],.fv-x').forEach(e=>e.click&&0)")
        await pg.screenshot(path=out+'fig.png')
        R['errors']=errs
        for k,v in R.items(): print(k,'=',json.dumps(v,ensure_ascii=False)[:300])
        await b.close()
asyncio.run(main())
