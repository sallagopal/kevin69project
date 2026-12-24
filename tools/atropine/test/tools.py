"""همهٔ ابزارها با انگشت شبیه‌سازی‌شده.  tools.py FILE [out-prefix]"""
import asyncio,sys,json
from playwright.async_api import async_playwright
f=sys.argv[1];out=sys.argv[2] if len(sys.argv)>2 else '/tmp/at-'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        c=await b.new_context(viewport={'width':412,'height':880},device_scale_factor=1.3,is_mobile=True,has_touch=True)
        pg=await c.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
        cdp=await c.new_cdp_session(pg);E=pg.evaluate;W=pg.wait_for_timeout
        LS=lambda k:E("k=>JSON.parse(localStorage.getItem('uro-atr2:v1:'+k))",k)
        async def show(sel,i=0):
            await E("([s,i])=>{window.__e=document.querySelectorAll(s)[i]}",[sel,i]);ok=0
            for k in range(80):
                d=await E("(()=>{var r=window.__e.getBoundingClientRect(),d=r.top+Math.min(r.height,500)/2-innerHeight*.42;window.scrollBy(0,d);return Math.abs(d)})()");await W(130)
                ok=ok+1 if d<3 else 0
                if ok>3: break
        async def word(sel,i=0,n=1):
            return await E("""([s,i,n])=>{var e=document.querySelectorAll(s)[i],w=document.createTreeWalker(e,4),t,k=0;while(t=w.nextNode()){if(t.parentElement.closest('.ui,.dam,.h'))continue;var m,re=/[\\u0600-\\u06ff\\u200c]{3,}/g;while(m=re.exec(t.nodeValue)){if(++k===n){var r=document.createRange();r.setStart(t,m.index);r.setEnd(t,m.index+m[0].length);var b=r.getBoundingClientRect();return {x:b.left+b.width/2,y:b.top+b.height/2,t:m[0],l:b.left,r:b.right}}}}}""",[sel,i,n])
        async def dbl(x,y): await pg.touchscreen.tap(x,y);await W(90);await pg.touchscreen.tap(x,y);await W(350)
        async def swipe(x1,x2,y):
            T=lambda t,x:cdp.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[] if t=='touchEnd' else [{'x':x,'y':y}]})
            await T('touchStart',x1)
            for k in range(1,9): await T('touchMove',x1+(x2-x1)*k/8);await W(16)
            await T('touchEnd',x2);await W(500)
        MT=lambda s:E("s=>[...document.querySelectorAll(s+' mark.hl')].map(m=>m.className.slice(-1)+':'+m.textContent)",s)
        await pg.goto('file://'+f);await W(2500)
        # ۱) هایلایت معمولی: دو تپ، کشیدن، کوتاه کردن
        await show('#ch6-s2 .dars p');w=await word('#ch6-s2 .dars>p',0,2);await dbl(w['x'],w['y']);print('double tap',w['t'],await MT('#ch6-s2'))
        await show('#ch6-s2 .damrow');w=await word('#ch6-s2 .damrow',0,2);await swipe(w['r']-2,w['l']-90,w['y']);print('swipe',await MT('#ch6-s2 .damrow'))
        a=await E("(()=>{var m=document.querySelector('#ch6-s2 .damrow mark').getBoundingClientRect();return [m.left,m.right,m.top+m.height/2]})()");await swipe(a[0]+3,a[0]+50,a[2]);print('swipe back trims',await MT('#ch6-s2 .damrow'))
        # ۲) تیتر جدول + داخل همان جدول؛ تیتر فلوچارت + داخل آن؛ جدولی که تیترش هایلایت نیست
        await show('#ch6-s2 .tcap',0);w=await word('#ch6-s2 .tcap',0,1);await swipe(w['r']-1,140,w['y']);await show('#ch6-s2 .tw td',4);w=await word('#ch6-s2 .tw td',4,1);await dbl(w['x'],w['y'])
        await show('#ch6-s2 .tcap',1);w=await word('#ch6-s2 .tcap',1,1);await swipe(w['r']-1,180,w['y']);await show('#ch6-s2 .node',1);w=await word('#ch6-s2 .node',1,1);await dbl(w['x'],w['y'])
        await show('#ch6-s1 .tw td',2);w=await word('#ch6-s1 .tw td',2,1);await dbl(w['x'],w['y']);await show('#ch2-s1 .flow .fb .node');w=await word('#ch2-s1 .flow .fb .node',0,1);await dbl(w['x'],w['y'])
        # ۳) کادر نئونی
        await show('#ch6-s2 .damrow .dam');r=await E("(()=>{var b=window.__e.getBoundingClientRect();return [b.left+b.width/2,b.top+b.height/2]})()");await dbl(*r);print('box',await LS('box'))
        # ۴) رمز
        await pg.tap('#hlDotR');await W(200);print('dot',await LS('act'),await LS('hr'))
        await show('#ch2-s1 .dars h4');w=await word('#ch2-s1 .dars h4',0,1);await dbl(w['x'],w['y'])
        await pg.tap('#hlDotR');await W(200);await show('#ch2-s1 .dars>ul>li');w=await word('#ch2-s1 .dars>ul>li',0,2);await dbl(w['x'],w['y']);w=await word('#ch2-s1 .dars>ul>li',0,4);await dbl(w['x'],w['y']);await pg.tap('#hlDot')
        # ۵) تست، نشان، سؤال قبل از متن، دوکلیدی، بی‌کلید
        await show('#q-6-1-1 .op',0);await pg.locator('#q-6-1-1 .op').nth(0).tap();await W(200);await pg.locator('#q-6-1-1 .star').tap();await pg.locator('#q-6-1-1').screenshot(path=out+'q.png')
        print('pre',await E("document.querySelectorAll('.pre').length"),await E("(()=>{var x=document.querySelector('#ch6-s1 .pre');return x.innerText.slice(0,160)})()"))
        await show('#ch6-s1 .pre li',3);await pg.locator('#ch6-s1 .pre li').nth(3).tap();await W(200);print('pre answered',await E("[document.querySelector('#ch6-s1 .pre .pr').textContent,document.querySelector('#q-6-1-3').className]"))
        for q,i in (('q-1-1-31',2),('q-5-2-6',1)): await show('#%s .op'%q,i);await pg.locator('#%s .op'%q).nth(i).tap();await W(200);print(q,await E("q=>document.querySelector('#'+q+' .q-res span').textContent",q))
        await show('#q-6-1-2 .show');await pg.locator('#q-6-1-2 .show').tap();await W(200);print('show',await E("[document.querySelector('#q-6-1-2 .q-res span').textContent,getComputedStyle(document.querySelector('#q-6-1-2 .ans')).display]"))
        await show('#ch6-s1 .ckp');await pg.locator('#ch6-s1 .ckp button:not(.rva)').tap();print('done',await LS('done'),'ans',await LS('ans'))
        # ۶) نوت
        await show('#ch6-s3 .dars p');w=await word('#ch6-s3 .dars>p',0,2);await pg.tap('#noteBtn');await W(300);await pg.touchscreen.tap(w['x'],min(w['y'],380));await W(400)
        await pg.fill('#noteEd textarea','**پیلونفریت** یعنی CVA tenderness\n- تب بالا\n- درد پهلو\n\n| دارو | مدت |\n|---|---|\n| Ciprofloxacin | ۷ روز |');await pg.screenshot(path=out+'noteed.png');await pg.tap('#noteEd [data-e=ok]');await W(900);await pg.screenshot(path=out+'note.png')
        print('note',await E("(()=>{var u=document.querySelector('.unote');return [u.previousElementSibling.tagName,u.parentElement.className,Object.keys(localStorage).filter(k=>k.includes('note:'))]})()"))
        # ۷) کشو
        await pg.tap('#navBtn');await W(500);await pg.screenshot(path=out+'toc.png');await pg.fill('#srch','پریاپیسم عود');await W(300);print('search',await E("[...document.querySelectorAll('#dTocl .tcs a')].map(a=>a.textContent)"));await pg.fill('#srch','')
        await pg.tap('.tabs [data-t=mk]')
        for m in ('hl','rz','nt','bm','wr'):
            await pg.tap('.sub-tabs [data-m=%s]'%m);await W(300)
            for x in (await pg.query_selector_all('#mkList .mkc:not(.open) .mkh'))[-1:]: await x.tap();await W(250)
            await pg.screenshot(path=out+m+'.png');print(m,await E("[...document.querySelectorAll('#mkList li')].map(l=>l.innerText.replace(/\\n+/g,' / ').slice(0,170)).slice(0,9)"))
        COPY="s=>{var t=null;Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:x=>{t=x;return Promise.resolve()}}});document.querySelector(s).click();return t}"
        print('--- copy normal\n',(await E(COPY,'#btnExport') or '')[:3000]);print('--- copy ramz\n',await E(COPY,'#btnExportR'))
        await pg.tap('.tabs [data-t=st]');await W(300);await pg.screenshot(path=out+'st.png');await E("document.querySelector('.dr-x').click()")
        # ۸) فلش‌کارت، جای‌خالی، تمرکز
        await show('#ch6-s2 .fcb');await pg.locator('#ch6-s2 .fcb button').tap();await W(400);await pg.screenshot(path=out+'fc.png');print('fc',await E("document.querySelector('.fc-box').innerText.slice(0,200)"));await E("document.querySelector('#fc').hidden=true")
        await E("document.querySelector('.modes [data-mode=cloze]').click()");await show('#ch6-s2 .tw');await pg.screenshot(path=out+'cloze.png');await E("document.querySelector('.modes [data-mode=cloze]').click()")
        await E("document.querySelector('.modes [data-mode=focus]').click()");await show('#ch6-s2 .tw tr',2);await W(500);await pg.screenshot(path=out+'focus.png');print('fx',await E("document.querySelectorAll('.fx').length"));await E("document.querySelector('.modes [data-mode=focus]').click()")
        # ۹) برگشت به جمع‌بندی
        await show('#ch6-sum .sgo',3);y=await E("Math.round(window.__e.getBoundingClientRect().top)");h=await E("window.__e.getAttribute('href')");await E("window.__e.click()");await W(1800);print('to',h,await E("h=>Math.round(document.querySelector(h).getBoundingClientRect().top)",h),'btn',await E("!document.getElementById('sumBack').hidden"));await pg.screenshot(path=out+'back.png');await pg.tap('#sumBack');await W(1800);print('back',y,await E("Math.round(window.__e.getBoundingClientRect().top)"),'btn hidden',await E("document.getElementById('sumBack').hidden"))
        # ۱۰) تم، جای مطالعه، چرخش
        await show('#ch9-s3 .dars>ul>li, #ch9-s3 .dars>p',2);await W(600);ty=await E("Math.round(window.__e.getBoundingClientRect().top)")
        await E("document.getElementById('themeBtn').click()");await W(300);print('theme',await LS('theme'))
        await pg.reload();await W(3000);Q="Math.round(document.querySelectorAll('#ch9-s3 .dars>ul>li, #ch9-s3 .dars>p')[2].getBoundingClientRect().top)";print('same place after reopen',ty,await E(Q),'theme',await E("document.documentElement.dataset.theme"),'marks',await E("document.querySelectorAll('main mark.hl').length"),'notes',await E("document.querySelectorAll('.unote').length"))
        await pg.set_viewport_size({'width':900,'height':405});await W(3500);print('turned',await E(Q))
        nd=await E("(async()=>{var z=[];for(var s of document.querySelectorAll('section.topic')){var k=s.querySelector('.fcb button');if(!k){z.push(s.id);continue}k.click();var b=document.querySelector('#fc');if(b.hidden)z.push(s.id);b.hidden=true}return z})()");print('topics without flashcards',nd)
        print('ERRORS',errs);await b.close()
asyncio.run(main())
