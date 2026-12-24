"""ابزارهای کتاب آمار با انگشت شبیه‌سازی‌شده.  tools.py FILE [out-prefix]"""
import asyncio,sys,json
from playwright.async_api import async_playwright
f=sys.argv[1];out=sys.argv[2] if len(sys.argv)>2 else '/tmp/amar-'
P='amar-book:v1:'
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(args=['--no-sandbox'])
        c=await br.new_context(viewport={'width':412,'height':880},device_scale_factor=1.3,is_mobile=True,has_touch=True)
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
        # آزمون سبک کتاب آمار: ابزارهای نورولوژی روی ساختار این کتاب + تکه‌های تازه (وایس، فرمول، گام، مثال)
        await show('#c1-t1 .blk>p',0);w=await word('#c1-t1 .blk>p',0,3);await dbl(w['x'],w['y']);R['dbl']=await E("[...document.querySelectorAll('mark.hl')].map(m=>m.textContent)")
        await show('#c1-t2 .dam',0);w=await word('#c1-t2 .dam',0,4);await swipe(w['r']-2,w['l']-70,w['y']);R['swipe']=await E("[...document.querySelectorAll('#c1-t2 .dam mark.hl')].map(m=>m.textContent)")
        await show('#c1-t2 caption',0);w=await word('#c1-t2 caption',0,1);await swipe(w['r']-1,w['l']-60,w['y'])
        await show('#c1 .algo>.t',0);w=await word('#c1 .algo>.t',0,1);await dbl(w['x'],w['y'])
        R['hl']=await E("(()=>{var a=JSON.parse(localStorage.getItem('%shl')||'null');return a?(Array.isArray(a)?a.length:Object.keys(a).length):null})()"%P)
        q=await E("document.querySelector('article.q').id")
        await show('#'+q+' .opts li',1);await pg.locator('#'+q+' .opts li').nth(1).tap();await W(300);await pg.locator('#'+q+' .star').tap();await W(200)
        R['answered']=await E("document.querySelectorAll('article.q.answered').length");R['exp']=await E("s=>getComputedStyle(document.querySelector(s+' .exp')).display",'#'+q)
        await show('#'+q+' .vc-b');await pg.locator('#'+q+' .vc-b').tap();await W(900);R['voice']=await E("s=>document.querySelector(s+' .vc-t').textContent",'#'+q)
        await pg.locator('#'+q+' .vc-s').tap();R['speed']=await E("s=>document.querySelector(s+' .vc-s').textContent",'#'+q)
        await show('.ckp');await pg.locator('.ckp button:not(.rva)').first.tap();R['done']=await LS('done')
        for s in ('.stp li','.exb .exq p','.eq'):
            if await E("s=>!!document.querySelector(s)",s):
                await show(s,0);b=await E("s=>{var r=document.querySelector(s).getBoundingClientRect();return {x:r.left+r.width/2,y:r.top+r.height/2}}",s);await dbl(b['x'],b['y'])
        await show('.rc',0);await pg.locator('.rc summary').first.tap();await W(200);R['rc']=await E("document.querySelectorAll('.rc[open]').length")
        await pg.tap('#navBtn');await W(500);R['drawer']=await E("!!document.querySelector('#drawer')");await pg.keyboard.press('Escape');await W(200)
        await pg.set_viewport_size({'width':880,'height':412});await W(900);await pg.screenshot(path=out+'land.jpg',type='jpeg',quality=50)
        await pg.set_viewport_size({'width':412,'height':880});await W(600)
        R['marks']=await E("document.querySelectorAll('mark.hl').length")
        R['errors']=errs
        for k,v in R.items(): print(k,'=',json.dumps(v,ensure_ascii=False)[:300])
        await br.close()
asyncio.run(main())
