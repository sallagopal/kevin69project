"""انتقال هایلایت از «آتروپین قبلی»: نتیجه در نسخهٔ قبل و تازه یکی است؟  mig.py OLDER(uro-atropine) OLD NEW"""
import asyncio,sys,json,random
from playwright.async_api import async_playwright
from same import ST
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);random.seed(3)
        pg=await b.new_page();await pg.goto('file://'+sys.argv[1]);await pg.wait_for_timeout(1500);T=(await pg.evaluate(ST))['text'];await pg.close()
        hl=[];pos=3000
        while pos<len(T)-500:
            pos+=random.randint(2500,6000);a=pos
            while a<len(T)-1 and not T[a].isalpha():a+=1
            hl.append({'s':a,'e':a+random.randint(15,90),'c':random.choice('ygpbsRY'),'k':'k%d'%a,'t':T[a:a+30]})
        out=[]
        for f in sys.argv[2:4]:
            c=await b.new_context(viewport={'width':412,'height':880});await c.add_init_script("localStorage.setItem('uro-atr:v1:hl',%s)"%json.dumps(json.dumps(hl)));pg=await c.new_page();er=[];pg.on('pageerror',lambda e:er.append(str(e)))
            await pg.goto('file://'+f);await pg.wait_for_timeout(2500);asked=await pg.evaluate("!!document.querySelector('#migdlg:not([hidden])')")
            await pg.evaluate("[...document.querySelectorAll('#migdlg button')].find(b=>b.textContent==='منتقل کن').click()");await pg.wait_for_timeout(3500)
            out.append(await pg.evaluate("[...document.querySelectorAll('main mark.hl')].map(m=>m.className+m.textContent)"));print(f[-20:],'پرسید',asked,'هایلایت',len(hl),'->',len(out[-1]),er,await pg.evaluate("document.querySelector('#migdlg b').textContent"));await c.close()
        print('SAME' if out[0]==out[1] else 'DIFF');await b.close()
asyncio.run(main())
