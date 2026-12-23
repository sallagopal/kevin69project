import asyncio,sys
from playwright.async_api import async_playwright
f=sys.argv[1]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        c=await b.new_context(viewport={'width':900,'height':405},device_scale_factor=1.3,is_mobile=True,has_touch=True)
        pg=await c.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.add_init_script("try{localStorage.setItem('neuro-book:v1:fs2','4')}catch(e){}")
        # the library way: book inside an iframe of a page that shrinks with the keyboard
        await pg.goto('file://'+f+'#c4-t12'); await pg.wait_for_timeout(2500)
        await pg.evaluate("document.getElementById('c4-t12').scrollIntoView()"); await pg.wait_for_timeout(700)
        cb0=await pg.evaluate("document.querySelectorAll('.cbk').length")
        await pg.tap('#navBtn'); await pg.wait_for_timeout(400)
        await pg.evaluate("""()=>{document.querySelector('.tabs [data-t=mk]').click();var l=document.getElementById('mkList');var li=document.createElement('div');li.innerHTML='<div class="rzed"><textarea dir="rtl">اختلال نگاه رو به بالا؛ مردمک‌های کوچک با واکنش کند</textarea><div class="mkbar"><button type="button" class="btn">ذخیره</button><button type="button" class="btn">انصراف</button></div></div>';l.prepend(li);var ta=li.querySelector('textarea');ta.style.height='80px';ta.focus()}""")
        await pg.set_viewport_size({'width':900,'height':145}); await pg.wait_for_timeout(900)
        await pg.screenshot(path='/home/claude/work/kb2-1.png')
        print(await pg.evaluate("({tight:document.documentElement.classList.contains('kb-tight'),r:JSON.stringify(document.querySelector('.rzed').getBoundingClientRect()),cbk:document.querySelectorAll('.cbk').length})"),'cbk before',cb0)
        await pg.evaluate("document.activeElement.blur()"); await pg.set_viewport_size({'width':900,'height':405}); await pg.wait_for_timeout(900)
        print('after',await pg.evaluate("document.documentElement.className"),await pg.evaluate("document.querySelectorAll('.cbk').length"),errs)
        await pg.screenshot(path='/home/claude/work/kb2-2.png')
        await b.close()
asyncio.run(main())
