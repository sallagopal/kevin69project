import asyncio,sys
from playwright.async_api import async_playwright
f=sys.argv[1]
FAKE="""(function(){var L=[];var vv={height:innerHeight,offsetTop:0,addEventListener:function(t,f){L.push(f)}};Object.defineProperty(window,'visualViewport',{value:vv});window.__kb=function(h){vv.height=h;L.forEach(function(f){f()})}})();try{localStorage.setItem('neuro-book:v1:fs2','4')}catch(e){}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        c=await b.new_context(viewport={'width':900,'height':405},device_scale_factor=1.3,is_mobile=True,has_touch=True)
        pg=await c.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.add_init_script(FAKE)
        await pg.goto('file://'+f+'#c4-t12'); await pg.wait_for_timeout(2500)
        # 1) rze editor (injected like the book builds it)
        await pg.tap('#navBtn'); await pg.wait_for_timeout(400)
        await pg.evaluate("""()=>{document.querySelector('.tabs [data-t=mk]').click();var l=document.getElementById('mkList');var li=document.createElement('div');li.innerHTML='<div class="rzed"><textarea dir="rtl">اختلال نگاه رو به بالا؛ مردمک‌های کوچک با واکنش کند</textarea><div class="mkbar"><button type="button" class="btn">ذخیره</button><button type="button" class="btn">انصراف</button></div></div>';l.prepend(li);var ta=li.querySelector('textarea');ta.style.height='80px';ta.focus()}""")
        await pg.evaluate("window.__kb(125)"); await pg.wait_for_timeout(500)
        await pg.screenshot(path='/home/claude/work/kb-1.png',clip={'x':0,'y':0,'width':900,'height':125})
        print(await pg.evaluate("({tight:document.documentElement.classList.contains('kb-tight'),r:JSON.stringify(document.querySelector('.rzed').getBoundingClientRect())})"))
        # click save while keyboard closing
        await pg.evaluate("document.querySelector('.rzed .btn').focus();window.__kb(405)"); await pg.wait_for_timeout(100)
        print('during', await pg.evaluate("document.documentElement.classList.contains('kb-tight')"))
        await pg.wait_for_timeout(600)
        print('after', await pg.evaluate("document.documentElement.classList.contains('kb-tight')"))
        # 2) search
        await pg.evaluate("document.querySelector('.tabs [data-t=toc]').click();document.getElementById('srch').focus();window.__kb(125)"); await pg.wait_for_timeout(500)
        await pg.screenshot(path='/home/claude/work/kb-2.png',clip={'x':0,'y':0,'width':900,'height':125})
        await pg.evaluate("document.activeElement.blur();window.__kb(405)"); await pg.wait_for_timeout(700)
        await pg.evaluate("document.querySelector('.dr-x').click()"); await pg.wait_for_timeout(400)
        # 3) note editor
        await pg.tap('#noteBtn'); await pg.wait_for_timeout(600)
        await pg.evaluate("document.querySelector('#noteEd textarea').focus();window.__kb(125)"); await pg.wait_for_timeout(500)
        await pg.screenshot(path='/home/claude/work/kb-3.png',clip={'x':0,'y':0,'width':900,'height':125})
        await pg.evaluate("document.activeElement.blur();window.__kb(405)"); await pg.wait_for_timeout(700)
        await pg.screenshot(path='/home/claude/work/kb-4.png')
        print('errs',errs,await pg.evaluate("document.documentElement.className"))
        await b.close()
asyncio.run(main())
