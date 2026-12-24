"""pos.py FILE PREFIX 'sel@i;sel@i'  : باز شدن دوبارهٔ کتاب همان‌جا"""
import asyncio,sys
from playwright.async_api import async_playwright
f,PX,sel=sys.argv[1:4]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        c=await b.new_context(viewport={'width':412,'height':880},is_mobile=True,has_touch=True)
        pg=await c.new_page();E=pg.evaluate
        await pg.goto('file://'+f);await pg.wait_for_timeout(9000)
        T="([q,i])=>Math.round(document.querySelectorAll(q)[i].getBoundingClientRect().top)"
        for q,i in [x.split('@') for x in sel.split(';')]:
            ok=0
            for k in range(80):
                d=await E("([q,i])=>{var r=document.querySelectorAll(q)[i].getBoundingClientRect(),d=r.top-200;window.scrollBy(0,d);return Math.abs(d)}",[q,int(i)]);await pg.wait_for_timeout(200)
                ok=ok+1 if d<3 else 0
                if ok>4: break
            await pg.wait_for_timeout(1500)
            a=await E(T,[q,int(i)]);P=await E("k=>localStorage.getItem(k+'pos')",PX)
            await pg.reload();r=[]
            for w in (500,1500,3000,3000): await pg.wait_for_timeout(w);r.append(await E(T,[q,int(i)]))
            P2=await E("k=>localStorage.getItem(k+'pos')",PX)
            print(q,i,a,'->',r,'same pos',P==P2, '' if P==P2 else P+P2)
        await b.close()
asyncio.run(main())
