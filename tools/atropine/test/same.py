"""متن و کلید کادرها با نسخهٔ قبل یکی است؟ + هایلایت، رمز، کادر، جواب، نشان، بخشِ خوانده‌شده، تم و جای مطالعهٔ ساخته‌شده در نسخهٔ قبل، در نسخهٔ تازه سر جایش است؟  same.py OLD NEW"""
import asyncio,sys,json,random
from playwright.async_api import async_playwright
ST="""()=>{var R='script,style,.ui,#drawer,#hlbar,#toast,#modal,#fc,.fab';var w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT,{acceptNode:n=>n.parentElement.closest(R)?2:1}),p=[],n;while(n=w.nextNode())p.push(n.nodeValue);
 var DM='.damrow,.ntr,.mnm,.tip,.warn,.imp,.starbox,.opinion,.newblk,.remind,.xref,.note,.rows>.sn',BX='td,th,.node,.step>.b,.split>div,h1,h2,h3,h4,.xh,.sumh,.sh,.tcap,.bt,.abx li,.fuh,.slab,.tn,.troot,.ttl,.sub2,.ssh,.tests-h,.sumhero',seen={},keys=[];
 document.querySelectorAll('main tr,main li,main :is('+DM+'),main :is('+BX+')').forEach(el=>{if(el.closest('.ui'))return;var b=el.tagName+'|'+el.textContent.replace(/\\s+/g,' ').trim().slice(0,60),n=seen[b]=(seen[b]||0)+1;keys.push(b+'|'+n)});return {text:p.join(''),keys:keys}}"""
MK="""()=>{var q=s=>[...document.querySelectorAll(s)];return {marks:q('main mark.hl').map(m=>m.className+'|'+m.textContent),bx:q('main .bx').map(m=>m.className.match(/bx-\\w/)[0]+'|'+m.textContent.slice(0,40)),ans:q('.q.answered').map(m=>m.id+(m.classList.contains('right')?'R':m.classList.contains('wrong')?'W':'-')+m.querySelector('.q-res span').textContent),
 bm:q('.q.marked').map(m=>m.id),done:q('.ckp button.done').map(b=>b.parentElement.dataset.s),dark:document.documentElement.getAttribute('data-theme')==='dark',store:JSON.parse(localStorage.getItem('uro-atr2:v1:hl')).length}}"""
AT="""()=>{var y=innerHeight*.15,b=null,d=1e9;document.querySelectorAll('main p,main li,main .qh,main tr').forEach(e=>{if(e.closest('.ui'))return;var r=e.getBoundingClientRect(),k=Math.abs(r.top-y);if(r.height&&k<d){d=k;b=e}});var s=b.closest('.topic');return [s&&s.id,b.textContent.trim().slice(0,30)]}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);bad=0
        async def run(f,kv=None,js=ST,wait=2500):
            c=await b.new_context(viewport={'width':412,'height':880});er=[]
            if kv: await c.add_init_script("if(!localStorage.getItem('seed')){localStorage.setItem('seed','1');localStorage.setItem('uro-atr2:theme','dark');var kv=%s;for(var k in kv)localStorage.setItem('uro-atr2:v1:'+k,JSON.stringify(kv[k]))}"%json.dumps(kv))
            pg=await c.new_page();pg.on('pageerror',lambda e:er.append(str(e)));await pg.goto('file://'+f);await pg.wait_for_timeout(wait);r=await pg.evaluate(js)
            if kv: r['at']=await pg.evaluate(AT)
            await c.close();return r,er
        A,e1=await run(sys.argv[1]);B,e2=await run(sys.argv[2]);print('errors',e1,e2)
        for k in A:
            x,y=(A[k].rstrip(),B[k].rstrip()) if k=='text' else (A[k],B[k]);print(k,len(x),'SAME' if x==y else 'DIFF');bad+=x!=y
        T=A['text'];L=len(T);random.seed(7);hl=[];pos=3000
        while pos<L-500:
            pos+=random.randint(900,3000);a=pos
            while a<L and not T[a].isalpha():a+=1
            e=a+random.randint(4,90)
            if a<L-100:hl.append({'s':a,'e':e,'c':random.choice('ygpbsRY'),'k':'k%d'%a,'t':T[a:a+30]})
        kv={'hl':hl,'box':{k:random.choice('ygpbs') for k in random.sample(A['keys'],60)},'ans':{'q-1-1-31':2,'q-4-1-12':0,'q-5-2-6':1,'q-6-1-1':1,'q-6-1-2':0,'q-6-1-3':-1,'q-12-1-13':-1},'bm':{'q-6-2-5':1,'q-9-1-4':1},'done':{'ch6-s1-h':1,'ch6-sum-h':1},'fs2':5}
        X,e1=await run(sys.argv[1],kv,MK);Y,e2=await run(sys.argv[2],kv,MK);print('errors',e1,e2)
        for k in X:
            if k=='at':continue
            print('saved',k,len(X[k]) if hasattr(X[k],'__len__') else X[k],'SAME' if X[k]==Y[k] else 'DIFF %r\n%r'%(X[k] if len(str(X[k]))<900 else '',Y[k] if len(str(Y[k]))<900 else ''));bad+=X[k]!=Y[k]
        # جای مطالعه: در نسخهٔ قبل اسکرول، در نسخهٔ تازه باز می‌شود
        for s in ('#ch6-s2','#ch9-s14','#ch3-s6'):
            c=await b.new_context(viewport={'width':412,'height':880});pg=await c.new_page();await pg.goto('file://'+sys.argv[1]);await pg.wait_for_timeout(1500)
            for k in range(6): await pg.evaluate("s=>scrollBy(0,document.querySelector(s).getBoundingClientRect().top+420)",s);await pg.wait_for_timeout(300)
            await pg.wait_for_timeout(700);ps=await pg.evaluate("localStorage.getItem('uro-atr2:v1:pos')");await c.close()
            Z,_=await run(sys.argv[2],{'pos':json.loads(ps),'hl':[]},MK,3500);ok=Z['at'][0]==json.loads(ps)['id'];bad+=not ok;print('pos',json.loads(ps),'->',Z['at'],'OK' if ok else 'BAD')
        print('همه‌چیز یکی است' if not bad else 'BAD %d'%bad);await b.close()
if __name__=="__main__": asyncio.run(main())
