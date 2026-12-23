import asyncio,sys
from playwright.async_api import async_playwright
f=sys.argv[1]
MARK="""()=>{function wrap(el,c,i,n){var w=document.createTreeWalker(el,NodeFilter.SHOW_TEXT),t;while(t=w.nextNode()){if(t.nodeValue.trim().length>3)break}if(!t)return 0;var r=document.createRange();r.setStart(t,0);r.setEnd(t,Math.min(t.length,n||12));var m=document.createElement('mark');m.className='hl hl-'+c;m.setAttribute('data-i',i);r.surroundContents(m);return 1}
 var tbs=[].filter.call(document.querySelectorAll('#c4-t1 table, #c4-t7 table'),function(t){return t.querySelector('caption')});var A=tbs[0],B=tbs[1];
 var o=[];o.push(wrap(A.querySelector('caption'),'y','k1',40));o.push(wrap(A.rows[2].cells[1],'g','k2',14));o.push(wrap(A.rows[4].cells[2],'y','k3',10));
 o.push(wrap(B.rows[2].cells[1],'p','k4',14));  // other table: caption not highlighted
 var p=document.querySelector('#c4-t1 .blk li');o.push(wrap(p,'y','k5',20));return o.join(',')+' | '+A.querySelector('caption').textContent.slice(0,40)+' | '+B.querySelector('caption').textContent.slice(0,40)}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        c=await b.new_context(viewport={'width':412,'height':880},device_scale_factor=1.4,is_mobile=True,has_touch=True)
        await c.grant_permissions(['clipboard-read','clipboard-write'])
        pg=await c.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto('file://'+f+'#c4-t1'); await pg.wait_for_timeout(2500)
        print(await pg.evaluate(MARK))
        await pg.tap('#navBtn'); await pg.wait_for_timeout(400)
        await pg.evaluate("document.querySelector('.tabs [data-t=mk]').click();document.querySelector('.sub-tabs [data-m=hl]').click()"); await pg.wait_for_timeout(600)
        print(await pg.evaluate("({lis:document.querySelectorAll('#mkList li').length,snips:[].map.call(document.querySelectorAll('#mkList .snip'),x=>x.textContent.slice(0,30)),hp:document.querySelectorAll('#mkList .hlatt .hp').length,atts:document.querySelectorAll('#mkList .hlatt').length})"))
        await pg.evaluate("var x=document.querySelector('#mkList .mkh');if(x)x.click()"); await pg.wait_for_timeout(400)
        await pg.screenshot(path='/home/claude/work/hl-1.png')
        await pg.evaluate("document.getElementById('mkList').closest('.pane').scrollBy(0,500)"); await pg.wait_for_timeout(300)
        await pg.screenshot(path='/home/claude/work/hl-2.png')
        print(await pg.evaluate("(function(){var t=null;var o=navigator.clipboard.writeText;navigator.clipboard.writeText=function(x){t=x;return Promise.resolve()};document.querySelector('#btnExport').click();return t})()"))
        print('errs',errs)
        await b.close()
asyncio.run(main())
