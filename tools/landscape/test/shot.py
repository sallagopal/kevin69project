import asyncio,sys
from playwright.async_api import async_playwright
f,out,anchor=sys.argv[1],sys.argv[2],sys.argv[3]
W=int(sys.argv[4]) if len(sys.argv)>4 else 900; H=int(sys.argv[5]) if len(sys.argv)>5 else 405
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        c=await b.new_context(viewport={'width':W,'height':H},device_scale_factor=1.5,is_mobile=True,has_touch=True)
        pg=await c.new_page()
        import os
        if os.environ.get('FS'): await pg.add_init_script("try{localStorage.setItem('neuro-book:v1:fs2','%s')}catch(e){}"%os.environ['FS'])
        if os.environ.get('TH'): await pg.add_init_script("try{localStorage.setItem('neuro-book:v1:theme','\"%s\"')}catch(e){}"%os.environ['TH'])
        await pg.goto('file://'+f+'#'+anchor)
        await pg.wait_for_timeout(2500)
        info=await pg.evaluate("""(a)=>{var e=document.getElementById(a);if(!e)return 'no el';e.scrollIntoView();var r=e.getBoundingClientRect();return {top:r.top,h:r.height,sy:scrollY,fs:getComputedStyle(document.documentElement).fontSize,dh:document.documentElement.scrollHeight}}""",anchor)
        print(info)
        for i in range(int(sys.argv[6]) if len(sys.argv)>6 else 3):
            await pg.wait_for_timeout(300)
            await pg.screenshot(path=f'{out}-{i}.png')
            await pg.evaluate(f"scrollBy(0,{H-60})")
        await b.close()
asyncio.run(main())
