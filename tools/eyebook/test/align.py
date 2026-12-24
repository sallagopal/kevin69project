import asyncio,sys
from playwright.async_api import async_playwright
f=sys.argv[1]
JS="""()=>{var res=[];document.querySelectorAll('.blk:not(.sb)').forEach(function(b){var r=b.getBoundingClientRect();if(!r.height||b.__h==null)return;var mid=r.left+r.width/2;
 var marks=[];[].forEach.call(b.querySelectorAll('.cbk'),function(k){marks.push(k)});[].forEach.call(b.querySelectorAll(':scope>*,:scope .hcard>*'),function(k){if(!k.classList.contains('cbk')&&getComputedStyle(k).columnSpan==='all'&&k.getBoundingClientRect().height)marks.push(k)});
 var edges=marks.map(function(e){var q=e.getBoundingClientRect();return [q.top,q.bottom]}).sort(function(p,q){return p[0]-q[0]});
 var rows=[],top=r.top;edges.forEach(function(q){rows.push([top,q[0]]);top=q[1]});rows.push([top,r.bottom]);
 var w=document.createTreeWalker(b,NodeFilter.SHOW_TEXT),n,rects=[];while(n=w.nextNode()){if(!n.nodeValue.trim()||n.parentElement.closest('.ui,.cbk,.ref'))continue;var p=n.parentElement.closest('.tw,.algo,.tw-pair,h3,.cbh');if(p&&getComputedStyle(p).columnSpan==='all')continue;if(n.parentElement.closest('.dam,.note,.fig,.tw,table,h4'))continue;var rg=document.createRange();rg.selectNodeContents(n);var cr=rg.getClientRects();for(var i=0;i<cr.length;i++)if(cr[i].height>8&&cr[i].width>2)rects.push(cr[i])}
 rows.forEach(function(row){if(row[1]-row[0]<20)return;var R=1e9,L=1e9;rects.forEach(function(q){if(q.top<row[0]-1||q.top>=row[1])return;if((q.left+q.right)/2>mid)R=Math.min(R,q.top);else L=Math.min(L,q.top)});
   if(R<1e9&&L<1e9)res.push({t:b.closest('section').id,d:Math.round((L-R)*10)/10})})});return res}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        c=await b.new_context(viewport={'width':900,'height':405},device_scale_factor=1,is_mobile=True,has_touch=True)
        pg=await c.new_page()
        await pg.add_init_script("try{localStorage.setItem('eye-testbook:v1:fs2','4');localStorage.setItem('eye-testbook:v1:pre','false')}catch(e){}")
        await pg.goto('file://'+f); await pg.wait_for_timeout(2000)
        ids=await pg.evaluate("[].map.call(document.querySelectorAll('section.topic'),t=>t.id)")
        for k in range(2):
            for i in ids:
                await pg.evaluate("(i)=>document.getElementById(i).scrollIntoView()",i); await pg.wait_for_timeout(260)
        await pg.wait_for_timeout(500)
        res=await pg.evaluate(JS)
        import collections
        print('rows',len(res),'aligned(<=1.5px)',sum(1 for x in res if abs(x['d'])<=1.5))
        c2=collections.Counter(round(x['d']) for x in res if abs(x['d'])>1.5); print(sorted(c2.items(),key=lambda x:-x[1])[:15])
        print([x for x in res if abs(x['d'])>1.5][:12])
        await b.close()
asyncio.run(main())
