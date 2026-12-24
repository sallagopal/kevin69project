"""متن و ترتیب کادرها با نسخهٔ قبل یکی است؟ + هایلایت/کادر/جواب/نشانِ ساخته‌شده در نسخهٔ قبل، در نسخهٔ تازه سر جایش است؟  same.py OLD NEW"""
import asyncio,sys,json,hashlib
from playwright.async_api import async_playwright
ST="""()=>{var R='script,style,.ui,#tocl,#drawer,#hlbar,#toast,#modal,#fc,.fab';var w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT,{acceptNode:n=>n.parentElement.closest(R)?2:1}),p=[],n;while(n=w.nextNode())p.push(n.nodeValue);
 var q=s=>[...document.querySelectorAll(s)],D='.damrow,.box,.case,.warnline',B='td,th,.node,.st,.split>div,.cards>div,.chip,.tl .ti,h1,h2,h3,h4,.ttl,.sub2,.ssh,.tests-h,.sumhero',u=l=>!l.closest('.ui'),t=e=>e.textContent.replace(/\\s+/g,' ').slice(0,60);
 return {text:p.join(''),tr:q('main tr').map(t),li:q('main li').filter(u).map(t),dm:q('main :is('+D+')').filter(u).map(t),ne:q('main :is('+B+')').filter(u).map(t)}}"""
MK="""()=>{var o={};o.marks=[...document.querySelectorAll('mark.hl')].map(m=>m.className+'|'+m.textContent);o.bx=[...document.querySelectorAll('.bx')].map(m=>m.className.match(/bx-\\w/)[0]+'|'+m.textContent.slice(0,40));o.ans=[...document.querySelectorAll('.q.answered')].map(m=>m.id+(m.classList.contains('right')?'R':'W'));o.bm=[...document.querySelectorAll('.q.marked')].map(m=>m.id);o.done=[...document.querySelectorAll('.ckp .done')].length;return o}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        res=[]
        for f in sys.argv[1:3]:
            c=await b.new_context(viewport={'width':412,'height':880});pg=await c.new_page();er=[];pg.on('pageerror',lambda e:er.append(str(e)))
            await pg.goto('file://'+f);await pg.wait_for_timeout(2500);res.append(await pg.evaluate(ST));print(f[-20:],'errors',er,len(res[-1]['text']));await c.close()
        import os;print('متن مشترک از اول تا نویسهٔ',len(os.path.commonprefix([res[0]['text'],res[1]['text']])),'؛ باقی‌مانده فقط فاصله:',not (res[0]['text'][len(os.path.commonprefix([res[0]['text'],res[1]['text']])):]+res[1]['text'][len(os.path.commonprefix([res[0]['text'],res[1]['text']])):]).strip())
        for k in res[0]: print(k,len(res[0][k]),'SAME' if res[0][k]==res[1][k] else 'DIFF')
        T=res[0]['text'];L=len(T);import random;random.seed(4);hl=[];pos=2000
        while pos<L-500:
            pos+=random.randint(3000,9000);a=pos
            while a<L and not T[a].isalpha():a+=1
            e=a+random.randint(4,60)
            if a<L-100:hl.append({'s':a,'e':e,'c':random.choice('ygpbs'),'k':'k%d'%a,'t':T[a:a+30]})
        kv={'hl':hl,'box':{'r40':'y','l700':'g','d55':'p','n900':'b','n5000':'s','l3000':'y','r600':'g'},'ans':{'c1-q1':3,'c2-q3':0,'c5-q9':1,'c13-q2':-1,'c21-q3':2},'bm':{'c3-q4':1},'done':{'c1-s1-h1':1},'fs2':5,'pos':{'id':'c8-s4','n':12,'o':10,'d':300,'t':''}}
        out=[]
        for f in sys.argv[1:3]:
            c=await b.new_context(viewport={'width':412,'height':880})
            await c.add_init_script("if(!localStorage.getItem('seed')){localStorage.setItem('seed','1');localStorage.setItem('theme','day');var kv=%s;for(var k in kv)localStorage.setItem('eye-testbook:v1:'+k,JSON.stringify(kv[k]))}"%json.dumps(kv))
            pg=await c.new_page();await pg.goto('file://'+f);await pg.wait_for_timeout(2500);out.append(await pg.evaluate(MK));out[-1]['fs']=await pg.evaluate("getComputedStyle(document.documentElement).fontSize");print('theme',await pg.evaluate("document.documentElement.className+' '+document.documentElement.getAttribute('data-theme')"));await c.close()
        for k in out[0]: print('saved',k,len(out[0][k]) if hasattr(out[0][k],'__len__') else out[0][k],'SAME' if out[0][k]==out[1][k] else 'DIFF %r %r'%(out[0][k],out[1][k]))
        await b.close()
asyncio.run(main())
