import asyncio,sys
from playwright.async_api import async_playwright
f=sys.argv[1]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        for (W,H) in [(900,405),(412,880)]:
            c=await b.new_context(viewport={'width':W,'height':H},device_scale_factor=1.3,is_mobile=True,has_touch=True)
            pg=await c.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
            await pg.add_init_script("try{localStorage.setItem('neuro-book:v1:fs2','4')}catch(e){}")
            await pg.goto('file://'+f); await pg.wait_for_timeout(2000)
            for kind in ['a.sgo','a.chip']:
                st=await pg.evaluate("""(k)=>{var a=[].filter.call(document.querySelectorAll('#c4-sum '+k),function(x){return !document.getElementById('c4-sum').contains(document.getElementById(x.getAttribute('href').slice(1)))})[2];var d=a.closest('details');if(d)d.open=true;a.scrollIntoView({block:'center'});window.__a=a;return a.textContent+' '+a.getAttribute('href')}""",kind)
                await pg.wait_for_timeout(1200)
                await pg.evaluate("window.__a.scrollIntoView({block:'center'})"); await pg.wait_for_timeout(500)
                y1=await pg.evaluate("[Math.round(window.__a.getBoundingClientRect().top),Math.round(scrollY)]")
                await pg.evaluate("window.__a.click()"); await pg.wait_for_timeout(1800)
                mid=await pg.evaluate("({y:Math.round(scrollY),btn:!!document.getElementById('sumBack')&&!document.getElementById('sumBack').hidden,tt:Math.round(document.getElementById(window.__a.getAttribute('href').slice(1)).getBoundingClientRect().top)})")
                await pg.screenshot(path=f'/home/claude/work/back-{W}-{kind[2:]}.png')
                await pg.evaluate("window.scrollBy(0,300)"); await pg.wait_for_timeout(400)
                await pg.tap('#sumBack'); await pg.wait_for_timeout(2000)
                y2=await pg.evaluate("[Math.round(window.__a.getBoundingClientRect().top),Math.round(scrollY),document.getElementById('sumBack').hidden]")
                print(W,kind,st,'before',y1,'at lesson',mid,'after back',y2)
            print('errs',errs); await c.close()
        await b.close()
asyncio.run(main())
