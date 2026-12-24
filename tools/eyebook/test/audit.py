import asyncio,sys,json
from playwright.async_api import async_playwright
f=sys.argv[1];W=int(sys.argv[2]);H=int(sys.argv[3]);fs=sys.argv[4] if len(sys.argv)>4 else None
JS="""()=>{var out=[],H=Math.max(220,innerHeight-26);
document.querySelectorAll('.blk:not(.sb)').forEach(function(b){var r=b.getBoundingClientRect();if(!r.height)return;
 var marks=[].slice.call(b.querySelectorAll('.cbk'));[].forEach.call(b.querySelectorAll(':scope>*,:scope .hcard>*'),function(k){if(!k.classList.contains('cbk')&&getComputedStyle(k).columnSpan==='all'&&k.getBoundingClientRect().height)marks.push(k)});
 marks=marks.map(function(e){return e.getBoundingClientRect()}).sort(function(p,q){return p.top-q.top});
 var top=r.top,mx=0,rows=0;marks.forEach(function(q){mx=Math.max(mx,q.top-top);rows++;top=q.bottom});mx=Math.max(mx,r.bottom-top);
 var t=b.closest('section');out.push({t:t?t.id:'',done:b.__h!=null,n:b.querySelectorAll('.cbk').length,mx:Math.round(mx),h:Math.round(r.height)})});
return {H:H,blks:out}}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        c=await b.new_context(viewport={'width':W,'height':H},device_scale_factor=1,is_mobile=True,has_touch=True)
        pg=await c.new_page()
        errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
        if fs:
            await pg.add_init_script("try{localStorage.setItem('eye-testbook:v1:fs2','%s')}catch(e){}"%fs)
        await pg.goto('file://'+f)
        await pg.wait_for_timeout(2000)
        txt0=await pg.evaluate("document.querySelector('main').textContent.length")
        ids=await pg.evaluate("[].map.call(document.querySelectorAll('section.topic'),t=>t.id)")
        import time;t0=time.time()
        for i in ids:
            await pg.evaluate("(i)=>document.getElementById(i).scrollIntoView()",i)
            await pg.wait_for_timeout(300)
        await pg.wait_for_timeout(500)
        for i in ids:
            await pg.evaluate("(i)=>document.getElementById(i).scrollIntoView()",i)
            await pg.wait_for_timeout(260)
        await pg.wait_for_timeout(500)
        res=await pg.evaluate(JS)
        txt1=await pg.evaluate("document.querySelector('main').textContent.length")
        Hh=res['H'];bl=res['blks']
        print('time',round(time.time()-t0),'H',Hh,'blks',len(bl),'done',sum(x['done'] for x in bl),'withcuts',sum(1 for x in bl if x['n']),'cuts',sum(x['n'] for x in bl),'text same',txt0==txt1, 'fs',await pg.evaluate("getComputedStyle(document.documentElement).fontSize"))
        bad=[x for x in bl if x['mx']>Hh+10]
        print('rows too tall:',len(bad));
        for x in sorted(bad,key=lambda x:-x['mx'])[:25]: print('  ',x)
        print('errors',errs[:5])
        await b.close()
asyncio.run(main())
